# Hinglytics AI

AI-powered Hinglish Review Intelligence for E-commerce.

Hinglytics AI is a B2B SaaS-style analytics platform for marketplaces and brands (Amazon, Flipkart, D2C) to upload review data, analyze sentiment, and monitor Hinglish language trends for business decisions.

## Product Highlights

- Stable FastAPI backend with safe-loaded sentiment inference and Hinglish normalization
- Single-review API inference via `POST /predict/text` (kept backward compatible)
- Bulk dataset upload and batch analysis via `POST /upload-dataset`
- Aggregate analytics via `GET /analytics`
- Enterprise dashboard UI with sidebar, KPI cards, charts, and review table

## Repository Layout

```text
project/
│── backend/
│   ├── model.py
│   ├── train.py
│   ├── api.py
│   ├── hinglish_generator.py
│   ├── preprocess.py
│   ├── explainability.py
│   ├── requirements.txt
│   ├── outputs/model/
│
│── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── services/
│
│── data/amazon.csv
│── README.md
```

## Hinglish Processing

`normalize_hinglish()` handles case-insensitive mapping before prediction:

- `acha`, `achha` -> `good`
- `bakwas`, `bekar` -> `bad`
- `mast` -> `excellent`
- `faltu` -> `useless`
- `zabardast` -> `amazing`

## Local Setup

## Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
python backend/train.py
uvicorn backend.api:app --reload --host 0.0.0.0 --port 8000
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

- `GET /` health check
- `POST /predict/text` with body:
  ```json
  { "text": "ye product bahut acha hai" }
  ```
- `POST /upload-dataset` with multipart CSV (`file`)
- `GET /analytics` for sentiment and Hinglish mix percentages

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Frontend (SaaS Dashboard)

- Sidebar navigation: Dashboard, Upload Dataset, Insights, Model Info
- Top bar branding: Hinglytics AI + product tagline
- Dashboard metrics: Total reviews, Positive %, Negative %, Neutral %
- Recharts visualizations: sentiment pie chart and language mix bar chart
- Review analytics table with confidence and sentiment badges
- CSV upload workflow with loading/error/success states

## Notes

- Backend startup is kept safe by avoiding heavy global model initialization
- `load_muril_model()` and `load_multimodal_model()` are retained as future upgrade placeholders
- Current system is production-friendly for demos, pilots, and iterative model upgrades
