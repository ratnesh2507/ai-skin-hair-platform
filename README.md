# AI Skin & Hair Analysis Platform

A full-stack web application that delivers personalised skin and hair care recommendations using deep learning image analysis and questionnaire-based profiling.

Users can upload a photo or answer a questionnaire — the platform classifies their skin or hair condition and recommends matching products from a curated catalogue.

---

## Architecture

```
ai-skin-hair-platform/
├── frontend/          # React 18 + TypeScript (Vite)
├── backend/           # Node.js + Express REST API
└── ml-service/        # Python FastAPI + TensorFlow ML service
```

The three services communicate over HTTP:

```
Browser → Express API → FastAPI ML Service
                      → MongoDB
                      → Cloudinary
```

---

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.9–3.12 (64-bit)
- MongoDB (local or Atlas)
- Cloudinary account

### 1. Clone

```bash
git clone https://github.com/ratnesh2507/ai-skin-hair-platform.git
cd ai-skin-hair-platform
```

### 2. ML Service

```bash
cd ml-service
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt

# Train the model first (requires dataset — see ml-service/README.md)
python train_skin_model.py
python train_hair_model.py

# Start the service
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. Backend

```bash
cd server
npm install
cp .env.example .env   # fill in your values
npm run dev
```

### 4. Frontend

```bash
cd frontend
npm install
# create .env with VITE_API_URL=http://localhost:5000/api
npm run dev
```

| Service    | URL                     |
| ---------- | ----------------------- |
| Frontend   | `http://localhost:5173` |
| Backend    | `http://localhost:5000` |
| ML Service | `http://localhost:8000` |

---

## Environment Variables

### `backend/.env`

```env
PORT=5000
MONGO_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
ML_SERVICE_URL=http://localhost:8000
```

> `ML_SERVICE_URL` must point to the FastAPI service (`8000`), not the Express server.

### `frontend/.env`

```env
VITE_API_URL=http://localhost:5000/api
```

### `ml-service/.env`

```env
MODEL_PATH=models/skin_hair_classifier.h5
MAX_FILE_SIZE_MB=10
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
LOG_LEVEL=INFO
```

---

## Features

**Two analysis modes — both produce the same output schema:**

- **Image Analysis** — upload or capture a photo; MobileNetV2 classifies the condition via FastAPI
- **Questionnaire** — answer structured questions; a local scoring engine classifies the condition

Both return a predicted condition, confidence score, analysis details, and recommended products.

**Supported conditions:**

| Condition   | DB Tag        |
| ----------- | ------------- |
| Acne        | `acne`        |
| Oily Skin   | `oily_skin`   |
| Dry Skin    | `dry_skin`    |
| Normal Skin | `normal_skin` |
| Oily Hair   | `oily_hair`   |
| Dry Hair    | `dry_hair`    |
| Normal Hair | `normal_hair` |
| Dandruff    | `dandruff`    |

Products in MongoDB must have `conditionTags` matching these values exactly.

---

## Tech Stack

| Layer      | Tech                                                             |
| ---------- | ---------------------------------------------------------------- |
| Frontend   | React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Zustand |
| Backend    | Node.js, Express, MongoDB, Mongoose, JWT, Multer, Cloudinary     |
| ML Service | Python, FastAPI, TensorFlow, MobileNetV2, Pillow                 |

---

## Docs

Each service has its own README:

- [`frontend/README.md`](./frontend/README.md) — pages, state management, env setup
- [`backend/README.md`](./backend/README.md) — API routes, analysis flow, schemas
- [`ml-service/README.md`](./ml-service/README.md) — model training, endpoints, file structure

---

## Production Notes

Restrict `CORS_ORIGINS` in `ml-service/.env` and update `allow_origins` in `main.py` to your actual frontend domain before deploying.

---

## Troubleshooting

**500 on image upload** — verify `ML_SERVICE_URL=http://localhost:8000` in `backend/.env`. Confirm the ML service is running: `curl http://localhost:8000/health`.

**No products returned** — seed the MongoDB `products` collection with documents containing `conditionTags` from the table above before testing.

**Model not loading** — run the training scripts before starting the ML service. Hit `/health` to confirm which models and class index files loaded successfully.

**Stale results page** — clear `vera-analysis-storage` from browser localStorage (DevTools → Application → Local Storage).
