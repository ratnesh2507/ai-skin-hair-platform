# ML Service — AI Skin & Hair Analysis

FastAPI service that uses a MobileNetV2-based model to classify skin and hair conditions from images.

---

## Supported Conditions

| Condition | Tag in DB   |
| --------- | ----------- |
| Acne      | `acne`      |
| Dry Skin  | `dry_skin`  |
| Oily Skin | `oily_skin` |
| Dandruff  | `dandruff`  |

---

## Setup

```bash
cd ml-service
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

---

## Training

### 1. Prepare your dataset

```
data/
├── train/
│   ├── acne/
│   ├── dry_skin/
│   ├── oily_skin/
│   └── dandruff/
└── validation/
    ├── acne/
    ├── dry_skin/
    ├── oily_skin/
    └── dandruff/
```

Minimum: 100 images/class. Recommended: 500+.

### 2. Train

```bash
python train_model.py
```

Saves the best model to `models/skin_hair_classifier.h5`.

### 3. Evaluate

```bash
python evaluate_model.py
```

Outputs a confusion matrix, per-class accuracy, and a classification report to `plots/`.

---

## Running the Server

```bash
uvicorn main:app --reload --port 8000
```

---

## API

### `GET /health`

```json
{
  "status": "running",
  "skin_model_loaded": true,
  "hair_model_loaded": false,
  "skin_classes_loaded": true,
  "hair_classes_loaded": false,
  "timestamp": "2024-02-16T10:30:00"
}
```

### `POST /predict/skin`

```
Content-Type: multipart/form-data
Body: file=<image>
```

```json
{
  "predicted_condition": "acne",
  "confidence": 0.8523,
  "all_predictions": {
    "acne": 0.8523,
    "dry_skin": 0.0821,
    "oily_skin": 0.0456,
    "dandruff": 0.02
  },
  "processing_time_ms": 245.67,
  "timestamp": "2024-02-16T10:30:15"
}
```

### `POST /predict/hair`

Same request/response shape as `/predict/skin`.

---

## Environment Variables

Create a `.env` file in `ml-service/`:

```env
MODEL_PATH=models/skin_hair_classifier.h5
MAX_FILE_SIZE_MB=10
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
LOG_LEVEL=INFO
```

---

## File Structure

```
ml-service/
├── main.py                       # FastAPI app
├── train_skin_model.py           # Training skin script
├── train_hair_model.py           # Training hair script
├── evaluate_model.py             # Evaluation script
├── test_api.py                   # API smoke tests
├── requirements.txt
├── data/                         # Training data (not committed)
├── models/                       # Saved model weights
│   ├── skin/
│   │   ├── skin_classifier.h5
│   │   └── class_indices.json
│   └── hair/
│       ├── hair_classifier.h5
│       └── class_indices.json
└── plots/                   # Training visualizations
```

---

## Troubleshooting

**Model not loading** — Run `python train_model.py` first. Check `/health` to confirm which models and class index files loaded successfully.

**TensorFlow DLL errors on Windows** — Ensure you're using 64-bit Python.

**`Cannot POST /predict/skin`** — The server isn't running, or `ML_SERVICE_URL` in your Express `.env` is pointing at the wrong port.

**Empty product recommendations** — The `predicted_condition` label returned by the model must exactly match a `conditionTags` value in your MongoDB products collection.
