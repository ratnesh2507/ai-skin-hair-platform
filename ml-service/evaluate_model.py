"""
Model Evaluation Script (Skin or Hair)

Usage:
    python evaluate_model.py --type skin
    python evaluate_model.py --type hair
"""

import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.metrics import classification_report, confusion_matrix
import json
import argparse

# ============================================
# ARGUMENT PARSER
# ============================================

parser = argparse.ArgumentParser()
parser.add_argument(
    "--type",
    required=True,
    choices=["skin", "hair"],
    help="Model type to evaluate"
)
args = parser.parse_args()

MODEL_TYPE = args.type

# ============================================
# PATH CONFIGURATION
# ============================================

MODEL_DIR = Path(f"models/{MODEL_TYPE}")
MODEL_PATH = MODEL_DIR / f"{MODEL_TYPE}_classifier.h5"
CLASS_INDEX_PATH = MODEL_DIR / "class_indices.json"
VAL_DIR = Path(f"data/{MODEL_TYPE}/test")

IMG_SIZE = (224, 224)
BATCH_SIZE = 32

# ============================================
# CUSTOM OBJECTS (required to load model)
# ============================================

def focal_loss(alpha=0.25, gamma=2.0):
    def loss_fn(y_true, y_pred):
        y_pred = tf.clip_by_value(y_pred, 1e-7, 1.0 - 1e-7)
        ce = -y_true * tf.math.log(y_pred)
        p_t = tf.reduce_sum(y_true * y_pred, axis=-1, keepdims=True)
        focal_weight = tf.pow(1.0 - p_t, gamma)
        focal = alpha * focal_weight * ce
        return tf.reduce_mean(tf.reduce_sum(focal, axis=-1))
    loss_fn.__name__ = "focal_loss"
    return loss_fn


class GeM(tf.keras.layers.Layer):
    def __init__(self, p=3.0, eps=1e-6, **kwargs):
        super().__init__(**kwargs)
        self.p_init = p
        self.eps = eps

    def build(self, input_shape):
        self.p = self.add_weight(
            name="p", shape=(), initializer=tf.constant_initializer(self.p_init),
            trainable=True, dtype=tf.float32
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


# ============================================
# FUNCTIONS
# ============================================

def load_model():
    print(f"\nLoading {MODEL_TYPE} model...")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}")

    # Pass custom objects so Keras can deserialize the saved model
    model = tf.keras.models.load_model(
        MODEL_PATH,
        custom_objects={
            "focal_loss": focal_loss(),
            "loss_fn": focal_loss(),
            "GeM": GeM
        }
    )
    print("✅ Model loaded successfully")
    return model


def load_class_names():
    if not CLASS_INDEX_PATH.exists():
        raise FileNotFoundError(f"class_indices.json not found at {CLASS_INDEX_PATH}")

    with open(CLASS_INDEX_PATH, "r") as f:
        class_indices = json.load(f)

    index_to_class = {v: k for k, v in class_indices.items()}
    class_names = [index_to_class[i] for i in range(len(index_to_class))]
    return class_names


def get_preprocessing_fn(model_type):
    """
    Returns the correct preprocessing function matching the training backbone.
    - MobileNetV2 models: use mobilenet_v2.preprocess_input
    - EfficientNet models: use efficientnet.preprocess_input
    Auto-detects based on backbone layer names.
    """
    # Peek at first layer name to detect backbone
    try:
        layer_names = [l.name for l in tf.keras.models.load_model(
            MODEL_PATH, custom_objects={"GeM": GeM, "focal_loss": focal_loss(), "loss_fn": focal_loss()}
        ).layers[:5]]
        is_efficientnet = any("efficientnet" in n.lower() for n in layer_names)
    except Exception:
        is_efficientnet = False

    if is_efficientnet:
        print("   Detected EfficientNet backbone — using EfficientNet preprocessing")
        from tensorflow.keras.applications.efficientnet import preprocess_input
    else:
        print("   Detected MobileNetV2 backbone — using MobileNetV2 preprocessing")
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

    return preprocess_input


def create_validation_generator(preprocess_fn):
    datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_fn
    )

    generator = datagen.flow_from_directory(
        VAL_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=False
    )

    return generator


def plot_confusion_matrix(cm, class_names):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Raw counts
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues',
        xticklabels=class_names, yticklabels=class_names, ax=axes[0]
    )
    axes[0].set_title(f'{MODEL_TYPE.capitalize()} — Raw Counts')
    axes[0].set_ylabel('True Label')
    axes[0].set_xlabel('Predicted Label')

    # Normalized (per-class recall)
    cm_norm = cm.astype(float) / cm.sum(axis=1, keepdims=True)
    sns.heatmap(
        cm_norm, annot=True, fmt='.2%', cmap='Blues',
        xticklabels=class_names, yticklabels=class_names, ax=axes[1]
    )
    axes[1].set_title(f'{MODEL_TYPE.capitalize()} — Per-Class Recall')
    axes[1].set_ylabel('True Label')
    axes[1].set_xlabel('Predicted Label')

    plt.tight_layout()

    save_path = f"plots/{MODEL_TYPE}_confusion_matrix.png"
    plt.savefig(save_path, dpi=150)
    print(f"✅ Saved: {save_path}")
    plt.show()


def evaluate():
    print("\n" + "=" * 60)
    print(f"📊 {MODEL_TYPE.upper()} MODEL EVALUATION")
    print("=" * 60)

    Path("plots").mkdir(exist_ok=True)

    model = load_model()
    class_names = load_class_names()
    preprocess_fn = get_preprocessing_fn(MODEL_TYPE)
    val_gen = create_validation_generator(preprocess_fn)

    print(f"\n📁 Validation samples: {val_gen.samples}")
    print(f"📁 Classes: {class_names}")

    print("\n🔮 Making predictions...")
    predictions = model.predict(val_gen, verbose=1)
    predicted_classes = np.argmax(predictions, axis=1)
    true_classes = val_gen.classes

    # Classification Report
    print("\n📈 Classification Report")
    report = classification_report(
        true_classes, predicted_classes,
        target_names=class_names, digits=4
    )
    print(report)

    report_dict = classification_report(
        true_classes, predicted_classes,
        target_names=class_names, output_dict=True
    )

    with open(f"models/{MODEL_TYPE}/classification_report.json", "w") as f:
        json.dump(report_dict, f, indent=2)
    print(f"✅ Report saved to models/{MODEL_TYPE}/classification_report.json")

    # Confusion Matrix (raw + normalized)
    cm = confusion_matrix(true_classes, predicted_classes)
    print("\n🎯 Confusion Matrix")
    print(cm)

    plot_confusion_matrix(cm, class_names)

    # Per-class breakdown
    print("\n📊 Per-Class Accuracy:")
    for i, name in enumerate(class_names):
        class_mask = true_classes == i
        class_acc = np.mean(predicted_classes[class_mask] == true_classes[class_mask])
        print(f"   {name}: {class_acc:.2%} ({class_mask.sum()} samples)")

    accuracy = np.mean(predicted_classes == true_classes)
    print(f"\n✅ Overall Accuracy: {accuracy:.4f} ({accuracy:.2%})")
    print("\n✅ Evaluation Completed!")


if __name__ == "__main__":
    evaluate()