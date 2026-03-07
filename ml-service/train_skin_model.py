"""
Production-Ready Skin Condition Classification Training Script

Features:
- MobileNetV2 Transfer Learning
- Computed Class Weights (from actual sample counts)
- Two-phase training (feature extraction + fine-tuning)
- ReduceLROnPlateau
- EarlyStopping
- CSV training logs
- Best model saving

Usage:
    python train_skin_model.py
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from sklearn.utils.class_weight import compute_class_weight
import numpy as np
import json
from pathlib import Path
from datetime import datetime
import os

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
    "initial_epochs": 25,        # FIX: increased from 20 — more room to converge
    "fine_tune_epochs": 15,      # FIX: increased from 10
    "initial_lr": 1e-3,
    "fine_tune_lr": 5e-6,        # FIX: lowered from 1e-5 — less risk of destroying pretrained weights
    "fine_tune_layers": 30       # FIX: now a positive int — unfreeze last 30 layers
}

# ==========================================================
# SETUP
# ==========================================================

def create_directories():
    Path("models/skin").mkdir(parents=True, exist_ok=True)
    print("✅ Model directory ready")


def create_data_loaders():
    # FIX: Added more aggressive augmentation to improve generalization
    train_datagen = keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_input,
        rotation_range=40,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.3,
        horizontal_flip=True,
        vertical_flip=True,             # FIX: added — skin images are orientation-agnostic
        brightness_range=[0.7, 1.3],
        channel_shift_range=20.0,       # FIX: added — simulate lighting/skin tone variation
        fill_mode="nearest"
    )

    # FIX: val_datagen must use preprocess_input, NOT rescale=1./255
    # The original code used rescale here — this caused a train/val preprocessing mismatch
    # which was silently corrupting validation accuracy
    val_datagen = keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_input
    )

    train_gen = train_datagen.flow_from_directory(
        CONFIG["train_dir"],
        target_size=CONFIG["img_size"],
        batch_size=CONFIG["batch_size"],
        class_mode="categorical",
        shuffle=True
    )

    val_gen = val_datagen.flow_from_directory(
        CONFIG["val_dir"],
        target_size=CONFIG["img_size"],
        batch_size=CONFIG["batch_size"],
        class_mode="categorical",
        shuffle=False  # Keep False for consistent evaluation
    )

    print(f"✅ Classes detected: {train_gen.class_indices}")

    # Save class indices for prediction mapping
    with open(CONFIG["class_indices_path"], "w") as f:
        json.dump(train_gen.class_indices, f, indent=2)

    return train_gen, val_gen


# ==========================================================
# CLASS WEIGHTS
# ==========================================================

def compute_class_weights(train_gen):
    """
    FIX: Compute class weights from actual sample counts instead of
    using arbitrary hardcoded values. This correctly handles whatever
    imbalance exists in YOUR dataset rather than assumed imbalance.
    """

    print("\n📊 Computing Class Weights from Dataset")

    labels = train_gen.classes
    class_indices = train_gen.class_indices
    num_classes = len(class_indices)

    # Count samples per class
    unique, counts = np.unique(labels, return_counts=True)
    print("Sample counts per class:")
    for idx, count in zip(unique, counts):
        class_name = [k for k, v in class_indices.items() if v == idx][0]
        print(f"   {class_name} (class {idx}): {count} samples")

    # sklearn's balanced compute
    weights = compute_class_weight(
        class_weight="balanced",
        classes=np.arange(num_classes),
        y=labels
    )

    class_weights = {i: weights[i] for i in range(num_classes)}

    print("\n🚀 Computed Class Weights:")
    for k, v in class_weights.items():
        print(f"   Class {k}: {v:.4f}")

    return class_weights


# ==========================================================
# MODEL
# ==========================================================

def create_model(num_classes):
    base_model = tf.keras.applications.MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(224, 224, 3)
    )

    base_model.trainable = False  # Phase 1: freeze backbone

    x = base_model.output
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.BatchNormalization()(x)      # FIX: added — stabilizes training

    # FIX: deeper head (256 → 128) gives more representational capacity
    x = layers.Dense(256, activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.3)(x)             # FIX: reduced from 0.4 — less aggressive

    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)

    # FIX: label_smoothing=0.1 — prevents overconfident predictions,
    # improves generalization especially with class imbalance
    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = keras.Model(inputs=base_model.input, outputs=outputs)

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["initial_lr"]),
        loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
        metrics=["accuracy", keras.metrics.Precision(), keras.metrics.Recall()]
    )

    return model, base_model


# ==========================================================
# CALLBACKS
# ==========================================================

def create_callbacks():
    return [
        keras.callbacks.ModelCheckpoint(
            CONFIG["model_save_path"],
            monitor="val_accuracy",
            save_best_only=True,
            mode="max",
            verbose=1
        ),
        keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=8,                     # FIX: increased from 6 — more time to recover
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.3,
            patience=3,
            min_lr=1e-7,                    # FIX: added floor to prevent LR going to zero
            verbose=1
        ),
        keras.callbacks.CSVLogger(CONFIG["training_log_path"])
    ]


# ==========================================================
# TRAINING
# ==========================================================

def train():
    print("\n" + "=" * 60)
    print("🧴 TRAINING SKIN MODEL (PRODUCTION MODE)")
    print("=" * 60)

    create_directories()

    train_gen, val_gen = create_data_loaders()
    class_weights = compute_class_weights(train_gen)

    model, base_model = create_model(num_classes=train_gen.num_classes)
    callbacks = create_callbacks()

    # ==============================
    # PHASE 1: Feature Extraction
    # ==============================

    print("\n🚀 Phase 1: Training classifier head...")

    history1 = model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=CONFIG["initial_epochs"],
        class_weight=class_weights,
        callbacks=callbacks
    )

    # ==============================
    # PHASE 2: Fine-Tuning
    # ==============================

    print("\n🔬 Phase 2: Fine-tuning last layers of MobileNetV2...")

    base_model.trainable = True

    # FIX: correct layer freezing — freeze all layers EXCEPT the last N
    # The original used a negative index which doesn't work correctly in a for loop
    total_layers = len(base_model.layers)
    freeze_until = total_layers - CONFIG["fine_tune_layers"]
    print(f"   Total base layers: {total_layers}")
    print(f"   Freezing layers 0–{freeze_until}, unfreezing last {CONFIG['fine_tune_layers']}")

    for layer in base_model.layers[:freeze_until]:
        layer.trainable = False

    # Also keep BatchNorm layers frozen during fine-tuning to prevent
    # running statistics from being corrupted by small fine-tune batches
    for layer in base_model.layers:
        if isinstance(layer, layers.BatchNormalization):
            layer.trainable = False

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["fine_tune_lr"]),
        loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
        metrics=["accuracy", keras.metrics.Precision(), keras.metrics.Recall()]
    )

    history2 = model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=CONFIG["fine_tune_epochs"],
        class_weight=class_weights,
        callbacks=callbacks
    )

    print("\n" + "=" * 60)
    print("✅ Training Completed Successfully!")
    print(f"📦 Best Model Saved At: {CONFIG['model_save_path']}")
    print(f"📊 Training Log Saved At: {CONFIG['training_log_path']}")
    print("=" * 60)


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":
    np.random.seed(42)
    tf.random.set_seed(42)
    train()