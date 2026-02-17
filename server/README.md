# Backend — AI Skin & Hair Platform

Express + MongoDB REST API for the AI Skin & Hair Analysis platform. Handles authentication, questionnaire scoring, image-based ML predictions, Cloudinary uploads, and product recommendations.

---

## Tech Stack

| Tool               | Purpose                 |
| ------------------ | ----------------------- |
| Node.js + Express  | API server              |
| MongoDB + Mongoose | Database                |
| JWT                | Authentication          |
| Multer             | Multipart file handling |
| Cloudinary         | Image storage           |
| Axios              | Requests to ML service  |
| dotenv             | Environment config      |

---

## Setup

```bash
cd backend
npm install
```

Create a `.env` file (see [Environment Variables](#environment-variables) below), then:

```bash
npm run dev   # development (nodemon)
npm start     # production
```

Server runs at `http://localhost:<PORT>` (default `5000`).

---

## Environment Variables

```env
PORT=5000
MONGO_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

ML_SERVICE_URL=http://localhost:8000
```

> **`ML_SERVICE_URL`** must point to the Python FastAPI service, not this Express server. Default FastAPI port is `8000`.

---

## API Routes

### Auth — `/api/auth`

| Method | Endpoint    | Auth | Description         |
| ------ | ----------- | ---- | ------------------- |
| POST   | `/register` | No   | Register a new user |
| POST   | `/login`    | No   | Login, returns JWT  |

### Submissions — `/api/submissions`

| Method | Endpoint         | Auth | Description                       |
| ------ | ---------------- | ---- | --------------------------------- |
| POST   | `/questionnaire` | Yes  | Submit skin or hair questionnaire |
| POST   | `/image`         | Yes  | Upload image for ML analysis      |

**Questionnaire body:**

```json
{
  "type": "skin",
  "answers": { "q1": "oily", "q2": "sensitive" }
}
```

**Image body:** `multipart/form-data` with fields `image` (file) and `type` (`skin` or `hair`).

### Products — `/api/products`

| Method | Endpoint | Auth | Description       |
| ------ | -------- | ---- | ----------------- |
| GET    | `/`      | No   | Get all products  |
| GET    | `/:id`   | No   | Get product by ID |

---

## Analysis Flow

**Questionnaire**

1. Answers are scored locally by `skinScoringService` or `hairScoringService`
2. Score output (e.g. `oily`, `dry`) is mapped to a DB `conditionTag` (e.g. `oily_skin`) via `skinTagMap` / `hairTagMap`
3. `Product.find({ category: type, conditionTags: conditionTag })` fetches recommendations
4. Submission is saved to MongoDB

**Image**

1. Multer stores the uploaded file in memory (`req.file.buffer`)
2. Buffer is forwarded to the ML service via `mlService.js` (`POST /predict/skin` or `/predict/hair`)
3. ML response `predicted_condition` is mapped to a DB `conditionTag` via `SKIN_CONDITION_TO_DB_TAG` / `HAIR_CONDITION_TO_DB_TAG`
4. Image is uploaded to Cloudinary
5. Products are fetched and submission saved to MongoDB

---

## File Structure

```
backend/
├── config/
│   ├── db.js                        # MongoDB connection
│   └── cloudinary.js                # Cloudinary config
├── controllers/
│   ├── authController.js
│   ├── submissionController.js      # Questionnaire + image submission logic
│   └── productController.js
├── middleware/
│   ├── authMiddleware.js            # JWT protect middleware
│   └── uploadMiddleware.js          # Multer (memoryStorage, 5MB limit)
├── models/
│   ├── User.js
│   ├── Submission.js
│   └── Product.js
├── routes/
│   ├── authRoutes.js
│   ├── submissionRoutes.js
│   └── productRoutes.js
├── services/
│   ├── mlService.js                 # Forwards image buffer to FastAPI, maps response to DB tag
│   ├── skinScoringService.js        # Local scoring logic for skin questionnaire
│   └── hairScoringService.js        # Local scoring logic for hair questionnaire
├── .env
├── .env.example
├── server.js
└── package.json
```

---

## Condition Tag Mapping

Questionnaire scoring and ML predictions both produce labels that are normalised to DB `conditionTags` before querying products.

**Skin**

| Raw value     | DB conditionTag |
| ------------- | --------------- |
| `oily`        | `oily_skin`     |
| `dry`         | `dry_skin`      |
| `normal`      | `normal_skin`   |
| `combination` | `oily_skin`     |
| `sensitive`   | `dry_skin`      |
| `acne`        | `acne`          |

**Hair**

| Raw value | DB conditionTag |
| --------- | --------------- |
| `oily`    | `oily_hair`     |
| `dry`     | `dry_hair`      |
| `normal`  | `normal_hair`   |

Products in MongoDB must have `conditionTags` values that match these exactly.

---

## Product Schema (expected)

```js
{
  name: String,
  category: "skin" | "hair",
  conditionTags: [String],   // e.g. ["oily_skin", "acne"]
  description: String,
  price: Number,
  imageUrl: String,
}
```

---

## Submission Schema (expected)

```js
{
  userId: ObjectId,
  type: "skin" | "hair",
  answers: Object,            // questionnaire only
  predictedCondition: String,
  analysisDetails: Object,
  recommendedProducts: [ObjectId],
  imageUrl: String,           // image submissions only
}
```

---

## Troubleshooting

**500 on `/api/submissions/image`** — Check the server logs. Common causes:

- `ML_SERVICE_URL` is set to the Express port (`5000`) instead of the FastAPI port (`8000`)
- The Python ML service isn't running — start it with `uvicorn main:app --port 8000`
- `req.file` is missing — confirm the route uses `upload.single("image")` and the frontend sends the field as `image`

**No products returned** — `Product.find()` returned an empty array. Verify your MongoDB `products` collection has documents with `conditionTags` matching the values in the mapping tables above.

**JWT errors** — Ensure `JWT_SECRET` in `.env` matches what was used to sign existing tokens, and that the frontend is sending `Authorization: Bearer <token>` on protected routes.

**Cloudinary upload failing** — Double-check all three Cloudinary env vars (`CLOUD_NAME`, `API_KEY`, `API_SECRET`). Test credentials at [console.cloudinary.com](https://console.cloudinary.com).
