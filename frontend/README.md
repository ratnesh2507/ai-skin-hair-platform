# Frontend — AI Skin & Hair Platform

React + TypeScript frontend for the AI Skin & Hair Analysis platform. Users can analyse their skin or hair via image upload or questionnaire, and receive personalised product recommendations.

---

## Tech Stack

| Tool                  | Purpose                        |
| --------------------- | ------------------------------ |
| React 18 + TypeScript | UI framework                   |
| Vite                  | Build tool                     |
| Tailwind CSS          | Styling                        |
| Framer Motion         | Animations                     |
| Zustand               | Client state (`analysisStore`) |
| React Router v6       | Routing                        |
| Axios                 | API requests                   |
| React Hot Toast       | Notifications                  |
| Lucide React          | Icons                          |

---

## Setup

```bash
cd frontend
npm install
npm run dev
```

App runs at `http://localhost:5173` by default.

### Environment Variables

Create a `.env` file in `frontend/`:

```env
VITE_API_URL=http://localhost:5000/api
```

This is used by `src/api/axiosInstance.ts` as the base URL for all requests.

---

## Pages

| Route                 | Component           | Description                                                              |
| --------------------- | ------------------- | ------------------------------------------------------------------------ |
| `/`                   | `Dashboard`         | Landing page                                                             |
| `/questionnaire/skin` | `QuestionnaireSkin` | Skin questionnaire (scored locally)                                      |
| `/questionnaire/hair` | `QuestionnaireHair` | Hair questionnaire (scored locally)                                      |
| `/image-analysis`     | `ImageAnalysis`     | Upload or capture photo for AI analysis                                  |
| `/results`            | `Results`           | Displays predicted condition, analysis details, and recommended products |

---

## Analysis Flow

There are two paths, both end at `/results`:

**Questionnaire**

1. User answers questions in `QuestionnaireSkin` or `QuestionnaireHair`
2. Answers are posted to `POST /api/submissions/questionnaire` with `{ type, answers }`
3. Response is stored in `analysisStore`
4. User is navigated to `/results`

**Image**

1. User uploads or captures a photo in `ImageAnalysis`
2. Image is posted to `POST /api/submissions/image` as `multipart/form-data` with fields `image` and `type`
3. Response is stored in `analysisStore`
4. User is navigated to `/results`

---

## State Management

Analysis results are persisted in Zustand with `localStorage` via the `persist` middleware (`vera-analysis-storage`).

```ts
// analysisStore.ts
{
  mode: "image" | "questionnaire" | null,
  predictedCondition: string | null,
  confidence: number | null,
  products: Product[],
  analysisDetails: SkinAnalysisDetails | HairAnalysisDetails | null,
}
```

`Results.tsx` reads directly from this store. Refreshing the page preserves the last analysis.

---

## File Structure

```
frontend/
├── public/
├── src/
│   ├── api/
│   │   └── axiosInstance.ts        # Axios instance with base URL + auth header
│   ├── components/
│   │   └── ImageAnalytics.tsx      # Displays raw prediction + processing time
│   ├── data/
│   │   ├── skinQuestions.ts        # Skin questionnaire questions + options
│   │   └── hairQuestions.ts        # Hair questionnaire questions + options
│   ├── layouts/
│   │   └── MainLayout.tsx          # Shared page wrapper
│   ├── pages/
│   │   ├── Home.tsx
│   │   ├── QuestionnaireSkin.tsx
│   │   ├── QuestionnaireHair.tsx
│   │   ├── ImageAnalysis.tsx
│   │   └── Results.tsx
│   ├── services/
│   ├── store/
│   │   └── analysisStore.ts        # Zustand store for analysis results
│   ├── App.tsx
│   └── main.tsx
├── .env
├── index.html
├── tailwind.config.ts
├── tsconfig.json
└── vite.config.ts
```

---

## Key Implementation Notes

**Auth** — `axiosInstance` attaches the JWT token from `localStorage` to every request. The token is set on login and cleared on logout.

**Image upload** — `ImageAnalysis.tsx` supports drag & drop, file picker, and `capture="environment"` for direct camera access on mobile. The field name sent in `FormData` is `image` — this must match `upload.single("image")` in the Express routes.

**Results** — If `products` is an empty array, the Results page should show a fallback message rather than a blank section. Verify your MongoDB products collection has documents with matching `conditionTags`.

---

## Build

```bash
npm run build
```

Output goes to `dist/`. To preview the production build locally:

```bash
npm run preview
```

---

## Troubleshooting

**Blank results / no products** — Check that `VITE_API_URL` points to the correct Express server port and that the server is running.

**`analysisStore` is stale** — Old analysis data persists in `localStorage` under the key `vera-analysis-storage`. Clear it manually in DevTools → Application → Local Storage if you need a fresh state during development.

**Image upload 500** — Confirm the Express server has `upload.single("image")` middleware on the `/api/submissions/image` route and that `ML_SERVICE_URL` in the server `.env` is set to `http://localhost:8000`.

**Camera not opening on desktop** — `capture="environment"` only triggers the native camera on mobile browsers. On desktop it falls back to a regular file picker.
