# Project Summary — AI Skin & Hair ML Service

FastAPI service using MobileNetV2 transfer learning to classify skin and hair conditions from images.

---

## What's Included

| File                                | Purpose                               |
| ----------------------------------- | ------------------------------------- |
| `main.py`                           | FastAPI application                   |
| `train_skin_model.py`               | Skin model training                   |
| `train_hair_model.py`               | Hair model training                   |
| `evaluate_model.py`                 | Evaluation, confusion matrix, metrics |
| `test_api.py`                       | API smoke tests                       |
| `requirements.txt`                  | Python dependencies                   |
| `Dockerfile` / `docker-compose.yml` | Container support                     |

---

## Quick Start

```bash
# 1. Install
python -m venv venv && venv\Scripts\activate  # or source venv/bin/activate
pip install -r requirements.txt

# 2. Train (after adding dataset)
python train_skin_model.py
python train_hair_model.py

# 3. Run
uvicorn main:app --reload --port 8000
```

---

## Supported Conditions

| Condition | Tag in DB   |
| --------- | ----------- |
| Acne      | `acne`      |
| Dry Skin  | `dry_skin`  |
| Oily Skin | `oily_skin` |
| Dandruff  | `dandruff`  |

---

## API Endpoints

| Endpoint        | Method | Purpose                    |
| --------------- | ------ | -------------------------- |
| `/`             | GET    | Service info               |
| `/health`       | GET    | Model + class index status |
| `/predict/skin` | POST   | Skin condition prediction  |
| `/predict/hair` | POST   | Hair condition prediction  |

Both predict endpoints accept `multipart/form-data` with a `file` field and return:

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

---

## File Structure

```
ml-service/
├── main.py
├── train_skin_model.py
├── train_hair_model.py
├── evaluate_model.py
├── test_api.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── data/                        # Training data (not committed)
│   ├── train/
│   └── validation/
├── models/
│   ├── skin/
│   │   ├── skin_classifier.h5
│   │   └── class_indices.json
│   └── hair/
│       ├── hair_classifier.h5
│       └── class_indices.json
└── plots/                       # Evaluation outputs
```

---

## Dataset Requirements

```
data/
├── train/
│   ├── acne/
│   ├── dry_skin/
│   ├── oily_skin/
│   └── dandruff/
└── validation/
    └── (same structure)
```

- Minimum: 100 images/class
- Recommended: 500+

---

## Environment Variables

```env
MODEL_PATH=models/skin_hair_classifier.h5
MAX_FILE_SIZE_MB=10
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
LOG_LEVEL=INFO
```

---

## Deployment

# Manual (production)

gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

---

## Troubleshooting

**Model not loading** — Train first with `train_skin_model.py` / `train_hair_model.py`. Check `/health` to see which models and class index files loaded.

**TensorFlow DLL errors on Windows** — Use 64-bit Python 3.9–3.12.

**`Cannot POST /predict/skin`** — Server isn't running, or `ML_SERVICE_URL` in your Express `.env` points at the wrong port (should be `8000`, not `5000`).

**Empty product recommendations** — `predicted_condition` from the model must exactly match a `conditionTags` value in your MongoDB products collection.
