from __future__ import annotations

import re
from io import StringIO
from pathlib import Path
from typing import Any, Callable, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Hinglytics AI",
    version="1.1.0",
    description="AI-powered Hinglish Review Intelligence for E-commerce",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_predictor: Optional[Callable[[str], list[dict[str, Any]]]] = None
ANALYTICS_STORE: dict[str, Any] = {"rows": [], "summary": None}
MODELS_DIR = Path(__file__).resolve().parent / "models"


def normalize_hinglish(text: str) -> str:
    replacements = {
        r"\bacha\b": "good",
        r"\bachha\b": "good",
        r"\bbakwas\b": "bad",
        r"\bmast\b": "excellent",
        r"\bbekar\b": "bad",
        r"\bfaltu\b": "useless",
        r"\bzabardast\b": "amazing",
    }
    processed = (text or "").strip()
    for pattern, replacement in replacements.items():
        processed = re.sub(pattern, replacement, processed, flags=re.IGNORECASE)
    return processed


def load_muril_model() -> Optional[object]:
    # TODO: load MuRIL-based Hinglish sentiment model lazily.
    raise NotImplementedError("MuRIL model loader not implemented yet")


def load_multimodal_model() -> Optional[object]:
    # TODO: integrate CLIP-based multimodal encoder safely.
    # TODO: add Grad-CAM generation hooks for image explainability.
    raise NotImplementedError("Multimodal model loader not implemented yet")


def _load_sklearn_predictor() -> Optional[Callable[[str], list[dict[str, Any]]]]:
    vectorizer_path = MODELS_DIR / "vectorizer.pkl"
    model_path = MODELS_DIR / "model.pkl"
    if not vectorizer_path.exists() or not model_path.exists():
        return None
    try:
        import joblib
    except Exception:
        return None
    try:
        vectorizer = joblib.load(vectorizer_path)
        model = joblib.load(model_path)
    except Exception:
        return None

    def predict_fn(text: str) -> list[dict[str, Any]]:
        features = vectorizer.transform([text])
        label = str(model.predict(features)[0]).upper()
        score = 0.5
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(features)[0]
            score = float(max(proba))
            if hasattr(model, "classes_"):
                classes = [str(c).upper() for c in model.classes_]
                max_idx = int(proba.argmax())
                label = classes[max_idx]
        return [{"label": label, "score": score}]

    return predict_fn


def get_predictor() -> Callable[[str], list[dict[str, Any]]]:
    global _predictor
    if _predictor is not None:
        return _predictor

    sklearn_predictor = _load_sklearn_predictor()
    if sklearn_predictor is not None:
        _predictor = sklearn_predictor
        return _predictor

    try:
        advanced_predictor = load_muril_model()
        if advanced_predictor is None:
            raise RuntimeError("Advanced predictor unavailable")
        _predictor = advanced_predictor
    except Exception:
        from transformers import pipeline

        _predictor = pipeline("sentiment-analysis")

    return _predictor


def _detect_review_column(df) -> str:
    candidates = ["review", "review_text", "text", "comment", "feedback", "content"]
    lowered_map = {str(col).strip().lower(): col for col in df.columns}
    for candidate in candidates:
        if candidate in lowered_map:
            return lowered_map[candidate]
    for col in df.columns:
        if str(df[col].dtype) == "object":
            return col
    raise ValueError("No text-like review column found in CSV")


def _is_hinglish_like(text: str) -> bool:
    if not text:
        return False
    markers = ("acha", "achha", "bakwas", "mast", "bekar", "faltu", "zabardast")
    t = text.lower()
    return any(m in t for m in markers)


def _map_sentiment(label: str, score: float) -> str:
    norm = (label or "").strip().upper()
    if "POS" in norm:
        return "POSITIVE"
    if "NEG" in norm:
        return "NEGATIVE"
    if "NEU" in norm:
        return "NEUTRAL"
    if score < 0.60:
        return "NEUTRAL"
    return "POSITIVE"


def analyze_dataset(df):
    review_col = _detect_review_column(df)
    predictor = get_predictor()
    results: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        review_raw = str(row.get(review_col, "") or "").strip()
        if not review_raw:
            continue
        processed_text = normalize_hinglish(review_raw)
        pred = predictor(processed_text)[0]
        confidence = float(pred.get("score", 0.0))
        sentiment = _map_sentiment(str(pred.get("label", "")), confidence)
        results.append(
            {
                "review": review_raw,
                "processed_text": processed_text,
                "sentiment": sentiment,
                "confidence": confidence,
                "is_hinglish": _is_hinglish_like(review_raw),
            }
        )
    return results


def _compute_analytics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(rows)
    if total == 0:
        return {
            "total_reviews": 0,
            "positive_percentage": 0.0,
            "negative_percentage": 0.0,
            "neutral_percentage": 0.0,
            "hinglish_percentage": 0.0,
            "rows": [],
        }
    pos = sum(1 for r in rows if r["sentiment"] == "POSITIVE")
    neg = sum(1 for r in rows if r["sentiment"] == "NEGATIVE")
    neu = sum(1 for r in rows if r["sentiment"] == "NEUTRAL")
    hing = sum(1 for r in rows if r["is_hinglish"])
    return {
        "total_reviews": total,
        "positive_percentage": round((pos / total) * 100, 2),
        "negative_percentage": round((neg / total) * 100, 2),
        "neutral_percentage": round((neu / total) * 100, 2),
        "hinglish_percentage": round((hing / total) * 100, 2),
        "rows": rows,
    }


@app.get("/")
def root():
    return {
        "status": "running",
        "product": "Hinglytics AI",
        "tagline": "AI-powered Hinglish Review Intelligence for E-commerce",
    }


@app.post("/predict/text")
def predict_text(data: dict):
    text = (data or {}).get("text", "")
    processed_text = normalize_hinglish(text)
    predictor = get_predictor()
    result = predictor(processed_text)
    return {
        "sentiment": result[0]["label"],
        "confidence": float(result[0]["score"]),
        "processed_text": processed_text,
    }


@app.post("/upload-dataset")
async def upload_dataset(file: UploadFile = File(...)):
    file_name = (file.filename or "").lower()
    if not file_name.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded CSV is empty")
    try:
        import pandas as pd
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="pandas is required for dataset upload but is not available",
        ) from exc

    try:
        text_data = content.decode("utf-8", errors="ignore")
        df = pd.read_csv(StringIO(text_data))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {exc}") from exc

    processed_rows = analyze_dataset(df)
    ANALYTICS_STORE["rows"] = processed_rows
    ANALYTICS_STORE["summary"] = _compute_analytics(processed_rows)
    return {
        "total_reviews": int(len(df)),
        "processed_reviews": int(len(processed_rows)),
        "status": "success",
    }


@app.get("/analytics")
def analytics():
    summary = ANALYTICS_STORE.get("summary")
    if not summary:
        return _compute_analytics([])
    return summary
