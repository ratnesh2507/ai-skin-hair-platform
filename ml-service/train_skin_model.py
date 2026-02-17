"""
Train Skin Condition Classification Model

Classes expected inside:
data/skin/train/
data/skin/validation/

Example:
- acne
- dry_skin
- oily_skin
- normal_skin

Usage:
    python train_skin_model.py
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import numpy as np
import json
from pathlib import Path
from datetime import datetime

# ============================================
# CONFIG
# ============================================
CONFIG = {
    "train_dir": "data/skin/train",
    "val_dir": "data/skin/validation",
    "model_save_path": "models/skin/skin_classifier.h5",
    "class_indices_path": "models/skin/class_indices.json",
    "img_size": (224, 224),
    "batch_size": 32,
    "epochs": 20,
    "learning_rate": 0.001
}

# ============================================
# SETUP
# ============================================
def create_directories():
    Path("models/skin").mkdir(parents=True, exist_ok=True)
    print("✅ Skin model directory ready")

def create_data_loaders():
    train_datagen = keras.preprocessing.image.ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2
    )

    val_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1./255)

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

# ============================================
# MODEL
# ============================================
def create_model(num_classes):
    base_model = tf.keras.applications.MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(224, 224, 3)
    )

    base_model.trainable = False

    model = keras.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.3),
        layers.Dense(128, activation="relu"),
        layers.Dropout(0.3),
        layers.Dense(num_classes, activation="softmax")
    ])

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=CONFIG["learning_rate"]),
        loss="categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model

# ============================================
# TRAINING
# ============================================
def train():
    print("\n🧴 TRAINING SKIN MODEL\n")

    create_directories()

    train_gen, val_gen = create_data_loaders()

    model = create_model(num_classes=train_gen.num_classes)

    callbacks = [
        keras.callbacks.ModelCheckpoint(
            CONFIG["model_save_path"],
            save_best_only=True,
            monitor="val_accuracy",
            mode="max"
        ),
        keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=5,
            restore_best_weights=True
        )
    ]

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=CONFIG["epochs"],
        callbacks=callbacks
    )

    print("\n✅ Skin model training completed!")
    print(f"Model saved to: {CONFIG['model_save_path']}")

if __name__ == "__main__":
    np.random.seed(42)
    tf.random.set_seed(42)
    train()
