from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import logging
from datetime import datetime
from typing import Dict, Optional
from pathlib import Path
import json

# ============================================
# LOGGING
# ============================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# APP INIT
# ============================================
app = FastAPI(
    title="AI Skin & Hair Analysis Service",
    version="2.0.0"
)

# ============================================
# CORS
# ============================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# PATHS
# ============================================
SKIN_MODEL_PATH = "models/skin/skin_classifier.h5"
HAIR_MODEL_PATH = "models/hair/hair_classifier.h5"

SKIN_CLASS_PATH = "models/skin/class_indices.json"
HAIR_CLASS_PATH = "models/hair/class_indices.json"

# ============================================
# RESPONSE MODELS
# ============================================
class PredictionResponse(BaseModel):
    predicted_condition: str
    confidence: float
    all_predictions: Dict[str, float]
    processing_time_ms: float
    timestamp: str


class HealthResponse(BaseModel):
    status: str
    skin_model_loaded: bool
    hair_model_loaded: bool
    skin_classes_loaded: bool
    hair_classes_loaded: bool
    timestamp: str


# ============================================
# LOAD HELPERS
# ============================================
def load_model_safe(path: str):
    p = Path(path)
    if not p.exists():
        logger.warning(f"⚠️  Model not found: {path}")
        return None
    try:
        model = tf.keras.models.load_model(path)
        logger.info(f"✅ Loaded model: {path}")
        return model
    except Exception as e:
        logger.error(f"❌ Failed to load model {path}: {e}")
        return None


def load_class_indices(path: str):
    """Returns an index→label dict, or None if file is missing/invalid."""
    p = Path(path)
    if not p.exists():
        logger.warning(f"⚠️  Class indices not found: {path}")
        return None
    try:
        with open(path, "r") as f:
            class_indices = json.load(f)
        # class_indices is label→index; reverse to index→label
        reversed_map = {v: k for k, v in class_indices.items()}
        logger.info(f"✅ Loaded class indices: {path} ({len(reversed_map)} classes)")
        return reversed_map
    except Exception as e:
        logger.error(f"❌ Failed to load class indices {path}: {e}")
        return None


# ============================================
# MODEL & CLASS LOADING
# ============================================
skin_model = load_model_safe(SKIN_MODEL_PATH)
hair_model = load_model_safe(HAIR_MODEL_PATH)

skin_classes = load_class_indices(SKIN_CLASS_PATH)
hair_classes = load_class_indices(HAIR_CLASS_PATH)


# ============================================
# IMAGE PREPROCESSING
# ============================================
def preprocess_image(image_bytes: bytes) -> np.ndarray:
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Could not decode image. Please upload a valid JPEG/PNG.")
    image = image.resize((224, 224))
    image_array = np.array(image, dtype=np.float32)
    image_array = tf.keras.applications.mobilenet_v2.preprocess_input(image_array)
    return np.expand_dims(image_array, axis=0)


def run_prediction(model, class_map: dict, image_bytes: bytes) -> PredictionResponse:
    start_time = datetime.now()

    processed = preprocess_image(image_bytes)
    predictions = model.predict(processed, verbose=0)

    predicted_index = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][predicted_index])

    if predicted_index not in class_map:
        raise HTTPException(
            status_code=500,
            detail=f"Predicted index {predicted_index} not in class map. "
                   f"Available indices: {list(class_map.keys())}"
        )

    predicted_label = class_map[predicted_index]

    all_predictions = {
        class_map[i]: float(predictions[0][i])
        for i in range(len(predictions[0]))
        if i in class_map
    }

    processing_time = (datetime.now() - start_time).total_seconds() * 1000

    return PredictionResponse(
        predicted_condition=predicted_label,
        confidence=round(confidence, 4),
        all_predictions=all_predictions,
        processing_time_ms=round(processing_time, 2),
        timestamp=datetime.now().isoformat()
    )


# ============================================
# HEALTH CHECK
# ============================================
@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="running",
        skin_model_loaded=skin_model is not None,
        hair_model_loaded=hair_model is not None,
        skin_classes_loaded=skin_classes is not None,
        hair_classes_loaded=hair_classes is not None,
        timestamp=datetime.now().isoformat()
    )


# ============================================
# SKIN PREDICTION
# ============================================
@app.post("/predict/skin", response_model=PredictionResponse)
async def predict_skin(file: UploadFile = File(...)):
    if skin_model is None:
        raise HTTPException(
            status_code=500,
            detail=f"Skin model not loaded. Expected at: {SKIN_MODEL_PATH}"
        )
    if skin_classes is None:
        raise HTTPException(
            status_code=500,
            detail=f"Skin class indices not loaded. Expected at: {SKIN_CLASS_PATH}"
        )

    image_bytes = await file.read()
    return run_prediction(skin_model, skin_classes, image_bytes)


# ============================================
# HAIR PREDICTION
# ============================================
# @app.post("/predict/hair", response_model=PredictionResponse)
# async def predict_hair(file: UploadFile = File(...)):
#     if hair_model is None:
#         raise HTTPException(status_code=500, detail="Hair model not loaded")

#     start_time = datetime.now()
#     image_bytes = await file.read()

#     processed = preprocess_image(image_bytes)
#     predictions = hair_model.predict(processed, verbose=0)

#     predicted_index = int(np.argmax(predictions[0]))
#     confidence = float(predictions[0][predicted_index])

#     predicted_label = hair_classes[predicted_index]

#     all_predictions = {
#         hair_classes[i]: float(predictions[0][i])
#         for i in range(len(hair_classes))
#     }

#     processing_time = (datetime.now() - start_time).total_seconds() * 1000

#     return PredictionResponse(
#         predicted_condition=predicted_label,
#         confidence=round(confidence, 4),
#         all_predictions=all_predictions,
#         processing_time_ms=round(processing_time, 2),
#         timestamp=datetime.now().isoformat()
#     )


# ============================================
# ROOT
# ============================================
@app.get("/")
def root():
    return {
        "message": "AI Skin & Hair Analysis Service v2",
        "endpoints": [
            "/predict/skin",
            "/predict/hair",
            "/health"
        ]
    }


# ============================================
# RUN
# ============================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
