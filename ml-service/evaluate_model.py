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
# FIX: import preprocess_input for correct preprocessing matching training
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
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
# FUNCTIONS
# ============================================

def load_model():
    print(f"\nLoading {MODEL_TYPE} model...")
    
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}")
    
    model = tf.keras.models.load_model(MODEL_PATH)
    print("✅ Model loaded successfully")
    return model


def load_class_names():
    if not CLASS_INDEX_PATH.exists():
        raise FileNotFoundError(f"class_indices.json not found at {CLASS_INDEX_PATH}")
    
    with open(CLASS_INDEX_PATH, "r") as f:
        class_indices = json.load(f)
    
    # Reverse dictionary (index → class)
    index_to_class = {v: k for k, v in class_indices.items()}
    class_names = [index_to_class[i] for i in range(len(index_to_class))]
    
    return class_names


def create_validation_generator():
    # FIX: Must use preprocess_input (scales to [-1, 1]), NOT rescale=1./255 (scales to [0, 1])
    # The original script had rescale=1./255 here, which caused a train/test mismatch.
    # MobileNetV2 was trained with preprocess_input and expects that normalization.
    # Using the wrong preprocessing here was silently producing wrong predictions
    # even from a well-trained model.
    datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        preprocessing_function=preprocess_input
    )
    
    generator = datagen.flow_from_directory(
        VAL_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=False  # Must be False for class label alignment
    )
    
    return generator


def plot_confusion_matrix(cm, class_names):
    plt.figure(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        xticklabels=class_names,
        yticklabels=class_names
    )
    plt.title(f'{MODEL_TYPE.capitalize()} Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    
    save_path = f"plots/{MODEL_TYPE}_confusion_matrix.png"
    plt.savefig(save_path)
    print(f"✅ Saved: {save_path}")
    plt.show()


def evaluate():
    print("\n" + "=" * 60)
    print(f"📊 {MODEL_TYPE.upper()} MODEL EVALUATION")
    print("=" * 60)

    Path("plots").mkdir(exist_ok=True)

    model = load_model()
    class_names = load_class_names()
    val_gen = create_validation_generator()

    print(f"\n📁 Validation samples: {val_gen.samples}")
    print(f"📁 Classes: {class_names}")

    print("\n🔮 Making predictions...")
    predictions = model.predict(val_gen, verbose=1)
    predicted_classes = np.argmax(predictions, axis=1)
    true_classes = val_gen.classes

    # Classification Report
    print("\n📈 Classification Report")
    report = classification_report(
        true_classes,
        predicted_classes,
        target_names=class_names,
        digits=4
    )
    print(report)

    report_dict = classification_report(
        true_classes,
        predicted_classes,
        target_names=class_names,
        output_dict=True
    )

    with open(f"models/{MODEL_TYPE}/classification_report.json", "w") as f:
        json.dump(report_dict, f, indent=2)

    print(f"✅ Report saved to models/{MODEL_TYPE}/classification_report.json")

    # Confusion Matrix
    cm = confusion_matrix(true_classes, predicted_classes)
    print("\n🎯 Confusion Matrix")
    print(cm)

    plot_confusion_matrix(cm, class_names)

    # Overall Accuracy
    accuracy = np.sum(predicted_classes == true_classes) / len(true_classes)
    print(f"\nOverall Accuracy: {accuracy:.4f} ({accuracy:.2%})")

    print("\n✅ Evaluation Completed!")


if __name__ == "__main__":
    evaluate()