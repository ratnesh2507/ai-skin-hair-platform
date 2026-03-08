"""
Skin Condition Classification - Optimized for Class Imbalance

Key improvements over v2 (81% → targeting 87%+):
- EfficientNetB0 backbone (better than MobileNetV2 on small datasets)
- Focal Loss (down-weights easy acne samples, focuses on hard minority classes)
- Oversampling minority classes to ~equal counts before augmentation
- Cosine annealing LR schedule (smoother than ReduceLROnPlateau)
- Mixup augmentation (forces softer class boundaries)
- GeM Pooling instead of GlobalAveragePooling (better feature aggregation)

Usage:
    python train_skin_model.py
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications.efficientnet import preprocess_input
from sklearn.utils.class_weight import compute_class_weight
import numpy as np
import json
from pathlib import Path
import os
import math

# ==========================================================
# CONFIG
# ==========================================================

CONFIG = {
    "train_dir": "data/skin/train",
    "val_dir": "data/skin/validation",
    "model_save_path": "models/skin/skin_classifier.h5",
    "class_indices_path": "models/skin/class_indices.json",
    "training_log_path": "models/skin/training_log.csv",
    "img_size": (224, 224),
    "batch_size": 32,
    "initial_epochs": 30,
    "fine_tune_epochs": 20,
    "initial_lr": 1e-3,
    "fine_tune_lr": 1e-5,
    "fine_tune_layers": 40,
    # Focal loss params — alpha penalizes easy classes, gamma focuses on hard examples
    "focal_alpha": 0.25,
    "focal_gamma": 2.0,
    # Mixup strength (0 = disabled, 0.2 = mild blending)
    "mixup_alpha": 0.2,
}

# ==========================================================
# FOCAL LOSS
# ==========================================================

def focal_loss(alpha=0.25, gamma=2.0):
    """
    Focal Loss for class imbalance.
    Down-weights well-classified examples (like acne with 100% recall)
    and focuses learning on hard, misclassified examples (minority classes).

    FL(p_t) = -alpha * (1 - p_t)^gamma * log(p_t)

    gamma=0 -> standard cross-entropy
    gamma=2 -> strongly focuses on hard examples
    """
    def loss_fn(y_true, y_pred):
        y_pred = tf.clip_by_value(y_pred, 1e-7, 1.0 - 1e-7)
        ce = -y_true * tf.math.log(y_pred)
        p_t = tf.reduce_sum(y_true * y_pred, axis=-1, keepdims=True)
        focal_weight = tf.pow(1.0 - p_t, gamma)
        focal = alpha * focal_weight * ce
        return tf.reduce_mean(tf.reduce_sum(focal, axis=-1))

    loss_fn.__name__ = "focal_loss"
    return loss_fn


# ==========================================================
# MIXUP AUGMENTATION
# ==========================================================

def mixup_data(x, y, alpha=0.2):
    """
    Mixup: blend two random training samples.
    Creates virtual examples: x_mix = lam*x1 + (1-lam)*x2
    Forces model to learn linear interpolations between classes,
    improving generalization on minority classes.
    """
    if alpha <= 0:
        return x, y

    batch_size = x.shape[0]
    if batch_size is None or batch_size < 2:
        return x, y

    lam = np.random.beta(alpha, alpha)
    lam = max(lam, 1 - lam)

    indices = np.random.permutation(batch_size)
    x_shuffled = x[indices]
    y_shuffled = y[indices]

    x_mix = lam * x + (1 - lam) * x_shuffled
    y_mix = lam * y + (1 - lam) * y_shuffled

    return x_mix, y_mix


# ==========================================================
# OVERSAMPLING
# ==========================================================

def oversample_minority_classes(train_dir, target_count=None):
    """
    Build a balanced list of (filepath, label) by oversampling minority classes.
    Instead of relying solely on class_weights, we physically repeat minority
    class samples so each class has ~equal representation per epoch.
    """
    import glob
    import random

    class_dirs = sorted([d for d in Path(train_dir).iterdir() if d.is_dir()])
    class_names = [d.name for d in class_dirs]

    class_samples = {}
    for class_dir in class_dirs:
        samples = (
            glob.glob(str(class_dir / "*.jpg")) +
            glob.glob(str(class_dir / "*.jpeg")) +
            glob.glob(str(class_dir / "*.png"))
        )
        class_samples[class_dir.name] = samples

    print("\n📊 Original class distribution:")
    for name, samples in class_samples.items():
        print(f"   {name}: {len(samples)} samples")

    if target_count is None:
        counts = [len(s) for s in class_samples.values()]
        # Use median to avoid inflating too much from the majority class
        target_count = int(np.median(counts))

    print(f"\n🎯 Oversampling minority classes to: {target_count} samples each")

    all_files = []
    all_labels = []

    for class_idx, (class_name, samples) in enumerate(class_samples.items()):
        if len(samples) < target_count:
            # Oversample: tile + sample
            oversampled = (samples * (target_count // len(samples) + 1))[:target_count]
        else:
            # Keep all majority class samples (don't undersample — use focal loss instead)
            oversampled = samples

        random.shuffle(oversampled)
        all_files.extend(oversampled)
        all_labels.extend([class_idx] * len(oversampled))

    # Shuffle combined list
    combined = list(zip(all_files, all_labels))
    random.shuffle(combined)
    all_files, all_labels = zip(*combined)

    print(f"\n✅ Balanced dataset: {len(all_files)} total samples")
    return list(all_files), list(all_labels), class_names


# ==========================================================
# CUSTOM DATA GENERATOR WITH MIXUP
# ==========================================================

class BalancedSkinGenerator(keras.utils.Sequence):
    """
    Custom generator that:
    1. Loads pre-balanced (oversampled) file list
    2. Applies per-sample augmentation
    3. Applies mixup between samples
    4. Uses EfficientNet preprocessing
    """

    def __init__(self, file_paths, labels, num_classes, img_size,
                 batch_size, augment=True, mixup_alpha=0.2):
        self.file_paths = file_paths
        self.labels = labels
        self.num_classes = num_classes
        self.img_size = img_size
        self.batch_size = batch_size
        self.augment = augment
        self.mixup_alpha = mixup_alpha
        self.indices = np.arange(len(file_paths))
        self.on_epoch_end()

    def __len__(self):
        return math.ceil(len(self.file_paths) / self.batch_size)

    def on_epoch_end(self):
        np.random.shuffle(self.indices)

    def _load_and_preprocess(self, path):
        img_raw = tf.io.read_file(path)
        try:
            img = tf.image.decode_image(img_raw, channels=3, expand_animations=False)
        except Exception:
            img = tf.zeros((*self.img_size, 3), dtype=tf.float32)
        img = tf.image.resize(img, self.img_size)
        img = tf.cast(img, tf.float32)
        img = preprocess_input(img)
        return img.numpy()

    def _augment(self, img):
        img = tf.image.random_flip_left_right(img)
        img = tf.image.random_flip_up_down(img)
        img = tf.image.random_brightness(img, 0.2)
        img = tf.image.random_contrast(img, 0.8, 1.2)
        img = tf.image.random_saturation(img, 0.8, 1.2)
        img = tf.image.random_hue(img, 0.05)
        return img.numpy()

    def __getitem__(self, idx):
        batch_indices = self.indices[
            idx * self.batch_size: (idx + 1) * self.batch_size
        ]

        batch_x = []
        batch_y = []

        for i in batch_indices:
            try:
                img = self._load_and_preprocess(self.file_paths[i])
                if self.augment:
                    img = self._augment(img)
            except Exception:
                img = np.zeros((*self.img_size, 3), dtype=np.float32)

            label = keras.utils.to_categorical(self.labels[i], num_classes=self.num_classes)
            batch_x.append(img)
            batch_y.append(label)

        x = np.array(batch_x, dtype=np.float32)
        y = np.array(batch_y, dtype=np.float32)

        if self.augment and self.mixup_alpha > 0:
            x, y = mixup_data(x, y, alpha=self.mixup_alpha)

        return x, y


# ==========================================================
# VALIDATION GENERATOR
# ==========================================================

def create_val_generator(val_dir, img_size, batch_size):
    val_datagen = keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_input
    )
    return val_datagen.flow_from_directory(
        val_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode="categorical",
        shuffle=False
    )


# ==========================================================
# GEM POOLING
# ==========================================================

class GeM(layers.Layer):
    """
    Generalized Mean Pooling.
    Learns the optimal pooling exponent p:
    - p=1  -> average pooling
    - p->inf -> max pooling
    - p~3  -> empirically best for fine-grained recognition tasks

    Better than fixed GAP for subtle skin condition differences.
    """
    def __init__(self, p=3.0, eps=1e-6, **kwargs):
        super().__init__(**kwargs)
        self.p_init = p
        self.eps = eps

    def build(self, input_shape):
        self.p = self.add_weight(
            name="p",
            shape=(),
            initializer=tf.constant_initializer(self.p_init),
            trainable=True,
            dtype=tf.float32
        )
        super().build(input_shape)

    def call(self, x):
        x = tf.clip_by_value(x, self.eps, tf.reduce_max(x))
        x = tf.pow(x, self.p)
        x = tf.reduce_mean(x, axis=[1, 2])
        x = tf.pow(x, 1.0 / self.p)
        return x

    def get_config(self):
        config = super().get_config()
        config.update({"p": self.p_init, "eps": self.eps})
        return config


# ==========================================================
# MODEL
# ==========================================================

def create_model(num_classes):
    # EfficientNetB0: better accuracy/parameter ratio than MobileNetV2
    # Especially effective for small, imbalanced datasets
    base_model = tf.keras.applications.EfficientNetB0(
        weights="imagenet",
        include_top=False,
        input_shape=(224, 224, 3)
    )

    base_model.trainable = False

    x = base_model.output
    x = GeM(name="gem_pooling")(x)
    x = layers.BatchNormalization()(x)

    x = layers.Dense(256, activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.35)(x)

    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.25)(x)

    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = keras.Model(inputs=base_model.input, outputs=outputs)

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["initial_lr"]),
        loss=focal_loss(alpha=CONFIG["focal_alpha"], gamma=CONFIG["focal_gamma"]),
        metrics=["accuracy", keras.metrics.Precision(), keras.metrics.Recall()]
    )

    print(f"\n✅ Model: EfficientNetB0 + GeM Pooling + Focal Loss")
    print(f"   Total params: {model.count_params():,}")

    return model, base_model


# ==========================================================
# COSINE LR SCHEDULE
# ==========================================================

def cosine_annealing_schedule(initial_lr, total_epochs):
    """
    Cosine annealing: smoothly decays LR following a cosine curve.
    More stable than ReduceLROnPlateau for imbalanced training.
    """
    def schedule(epoch, lr):
        return initial_lr * 0.5 * (1 + math.cos(math.pi * epoch / total_epochs))
    return schedule


# ==========================================================
# CALLBACKS
# ==========================================================

def create_callbacks(phase, total_epochs, initial_lr):
    return [
        keras.callbacks.ModelCheckpoint(
            CONFIG["model_save_path"],
            monitor="val_accuracy",
            save_best_only=True,
            mode="max",
            verbose=1
        ),
        keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.LearningRateScheduler(
            cosine_annealing_schedule(initial_lr, total_epochs),
            verbose=0
        ),
        keras.callbacks.CSVLogger(
            CONFIG["training_log_path"],
            append=(phase == 2)
        )
    ]


# ==========================================================
# TRAINING
# ==========================================================

def train():
    print("\n" + "=" * 60)
    print("🧴 SKIN MODEL v3 — IMBALANCE-FOCUSED TRAINING")
    print("=" * 60)

    Path("models/skin").mkdir(parents=True, exist_ok=True)

    # Build balanced training set
    file_paths, labels, class_names = oversample_minority_classes(CONFIG["train_dir"])
    num_classes = len(class_names)

    # Save class indices
    class_indices = {name: idx for idx, name in enumerate(class_names)}
    with open(CONFIG["class_indices_path"], "w") as f:
        json.dump(class_indices, f, indent=2)
    print(f"\n✅ Class indices: {class_indices}")

    # Generators
    train_gen = BalancedSkinGenerator(
        file_paths=file_paths,
        labels=labels,
        num_classes=num_classes,
        img_size=CONFIG["img_size"],
        batch_size=CONFIG["batch_size"],
        augment=True,
        mixup_alpha=CONFIG["mixup_alpha"]
    )

    val_gen = create_val_generator(CONFIG["val_dir"], CONFIG["img_size"], CONFIG["batch_size"])

    model, base_model = create_model(num_classes=num_classes)

    # ==============================
    # PHASE 1: Feature Extraction
    # ==============================
    print("\n🚀 Phase 1: Training classifier head (backbone frozen)...")

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=CONFIG["initial_epochs"],
        callbacks=create_callbacks(
            phase=1,
            total_epochs=CONFIG["initial_epochs"],
            initial_lr=CONFIG["initial_lr"]
        )
    )

    # ==============================
    # PHASE 2: Fine-Tuning
    # ==============================
    print("\n🔬 Phase 2: Fine-tuning last layers of EfficientNetB0...")

    base_model.trainable = True
    total_layers = len(base_model.layers)
    freeze_until = total_layers - CONFIG["fine_tune_layers"]
    print(f"   Total layers: {total_layers} | Unfreezing last {CONFIG['fine_tune_layers']}")

    for layer in base_model.layers[:freeze_until]:
        layer.trainable = False

    # Keep BatchNorm frozen — small batches corrupt running stats
    for layer in base_model.layers:
        if isinstance(layer, layers.BatchNormalization):
            layer.trainable = False

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["fine_tune_lr"]),
        loss=focal_loss(alpha=CONFIG["focal_alpha"], gamma=CONFIG["focal_gamma"]),
        metrics=["accuracy", keras.metrics.Precision(), keras.metrics.Recall()]
    )

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=CONFIG["fine_tune_epochs"],
        callbacks=create_callbacks(
            phase=2,
            total_epochs=CONFIG["fine_tune_epochs"],
            initial_lr=CONFIG["fine_tune_lr"]
        )
    )

    print("\n" + "=" * 60)
    print("✅ Training Complete!")
    print(f"📦 Model: {CONFIG['model_save_path']}")
    print(f"📊 Log:   {CONFIG['training_log_path']}")
    print("=" * 60)


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":
    np.random.seed(42)
    tf.random.set_seed(42)
    train()