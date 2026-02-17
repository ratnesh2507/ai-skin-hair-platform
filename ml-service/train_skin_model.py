"""
Production-Ready Skin Condition Classification Training Script

Features:
- MobileNetV2 Transfer Learning
- Class Weights (for imbalance handling)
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
    "initial_epochs": 20,
    "fine_tune_epochs": 10,
    "initial_lr": 1e-3,
    "fine_tune_lr": 1e-5,
    "fine_tune_at": -50  # Unfreeze last 30 layers
}

# ==========================================================
# SETUP
# ==========================================================

def create_directories():
    Path("models/skin").mkdir(parents=True, exist_ok=True)
    print("✅ Model directory ready")


def create_data_loaders():
    train_datagen = keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_input,
        rotation_range=40,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.3,
        horizontal_flip=True,
        brightness_range=[0.7, 1.3],
        fill_mode="nearest"
    )

    val_datagen = keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_input
    )

    train_gen = train_datagen.flow_from_directory(
        CONFIG["train_dir"],
        target_size=CONFIG["img_size"],
        batch_size=CONFIG["batch_size"],
        class_mode="categorical"
    )

    val_gen = val_datagen.flow_from_directory(
        CONFIG["val_dir"],
        target_size=CONFIG["img_size"],
        batch_size=CONFIG["batch_size"],
        class_mode="categorical"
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
    Manually tuned class weights based on dataset difficulty.
    Order assumed:
    {'acne': 0, 'dry_skin': 1, 'normal_skin': 2, 'oily_skin': 3}
    """

    print("\n📊 Using Manually Tuned Class Weights")

    class_indices = train_gen.class_indices
    print("Detected class order:", class_indices)

    class_weights = {}

    for class_name, index in class_indices.items():

        if class_name == "acne":
            class_weights[index] = 2.5

        elif class_name == "dry_skin":
            class_weights[index] = 1.5

        elif class_name == "normal_skin":
            class_weights[index] = 1.2

        elif class_name == "oily_skin":
            class_weights[index] = 1.5

    print("\n🚀 Final Class Weights:")
    for k, v in class_weights.items():
        print(f"   Class {k}: {v}")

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
    x = layers.Dropout(0.4)(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.4)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = keras.Model(inputs=base_model.input, outputs=outputs)

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["initial_lr"]),
        loss="categorical_crossentropy",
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
            patience=6,
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.3,
            patience=3,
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

    for layer in base_model.layers[:CONFIG["fine_tune_at"]]:
        layer.trainable = False

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["fine_tune_lr"]),
        loss="categorical_crossentropy",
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
