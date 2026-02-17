from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import logging
from datetime import datetime
from typing import Dict, List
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

INPUT_SHAPE = (224, 224, 3)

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
    timestamp: str


# ============================================
# LOAD MODELS
# ============================================
def load_model(path):
    if not Path(path).exists():
        logger.warning(f"Model not found at {path}")
        return None

    model = tf.keras.models.load_model(path)
    logger.info(f"✅ Loaded model from {path}")
    return model


def load_class_indices(path):
    if not Path(path).exists():
        return None

    with open(path, "r") as f:
        class_indices = json.load(f)

    # Reverse mapping index -> label
    return {v: k for k, v in class_indices.items()}


skin_model = load_model(SKIN_MODEL_PATH)
hair_model = load_model(HAIR_MODEL_PATH)

skin_classes = load_class_indices(SKIN_CLASS_PATH)
hair_classes = load_class_indices(HAIR_CLASS_PATH)

# ============================================
# IMAGE PREPROCESSING
# ============================================
def preprocess_image(image_bytes: bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize((224, 224))
    image_array = np.array(image, dtype=np.float32)
    image_array = tf.keras.applications.mobilenet_v2.preprocess_input(image_array)
    return np.expand_dims(image_array, axis=0)


# ============================================
# HEALTH CHECK
# ============================================
@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="running",
        skin_model_loaded=skin_model is not None,
        hair_model_loaded=hair_model is not None,
        timestamp=datetime.now().isoformat()
    )


# ============================================
# SKIN PREDICTION
# ============================================
@app.post("/predict/skin", response_model=PredictionResponse)
async def predict_skin(file: UploadFile = File(...)):
    if skin_model is None:
        raise HTTPException(status_code=500, detail="Skin model not loaded")

    start_time = datetime.now()
    image_bytes = await file.read()

    processed = preprocess_image(image_bytes)
    predictions = skin_model.predict(processed, verbose=0)

    predicted_index = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][predicted_index])

    predicted_label = skin_classes[predicted_index]

    all_predictions = {
        skin_classes[i]: float(predictions[0][i])
        for i in range(len(skin_classes))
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
