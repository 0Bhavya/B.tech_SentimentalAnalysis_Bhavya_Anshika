from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split


ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT_DIR / "data" / "ar" / "Reviews.csv"
MODELS_DIR = ROOT_DIR / "backend" / "models"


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
    processed = (text or "").strip().lower()
    for pattern, replacement in replacements.items():
        processed = re.sub(pattern, replacement, processed, flags=re.IGNORECASE)
    processed = re.sub(r"[^a-z0-9\s]", " ", processed)
    processed = re.sub(r"\s+", " ", processed).strip()
    return processed


def _derive_sentiment_from_rating(value: str) -> str:
    text = str(value)
    match = re.search(r"(\d+)", text)
    if not match:
        return "NEUTRAL"
    rating = int(match.group(1))
    if rating >= 4:
        return "POSITIVE"
    if rating <= 2:
        return "NEGATIVE"
    return "NEUTRAL"


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    lower_cols = {c.lower().strip(): c for c in df.columns}

    review_col = None
    for candidate in ["review", "text", "review text", "review_text"]:
        if candidate in lower_cols:
            review_col = lower_cols[candidate]
            break
    if review_col is None:
        raise ValueError("No review column found. Expected one of: review/Text/Review Text.")

    sentiment_col = None
    for candidate in ["sentiment", "label", "rating"]:
        if candidate in lower_cols:
            sentiment_col = lower_cols[candidate]
            break

    cleaned = pd.DataFrame()
    cleaned["review"] = df[review_col].astype(str).str.strip()
    if sentiment_col is None:
        cleaned["sentiment"] = "NEUTRAL"
    elif sentiment_col.lower().strip() == "rating":
        cleaned["sentiment"] = df[sentiment_col].map(_derive_sentiment_from_rating)
    else:
        cleaned["sentiment"] = df[sentiment_col].astype(str).str.strip().str.upper()

    cleaned = cleaned.dropna(subset=["review", "sentiment"])
    cleaned = cleaned[cleaned["review"].str.len() > 0]
    cleaned = cleaned.drop_duplicates(subset=["review"]).reset_index(drop=True)
    cleaned["sentiment"] = cleaned["sentiment"].replace(
        {
            "POS": "POSITIVE",
            "NEG": "NEGATIVE",
            "NEU": "NEUTRAL",
            "1": "NEGATIVE",
            "2": "NEGATIVE",
            "3": "NEUTRAL",
            "4": "POSITIVE",
            "5": "POSITIVE",
        }
    )
    cleaned = cleaned[cleaned["sentiment"].isin(["POSITIVE", "NEGATIVE", "NEUTRAL"])].reset_index(drop=True)
    return cleaned


def preprocess_text(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["review"] = df["review"].astype(str).map(normalize_hinglish)
    df = df[df["review"].str.len() > 0].reset_index(drop=True)
    return df


def train_and_evaluate(df: pd.DataFrame) -> Tuple[TfidfVectorizer, LogisticRegression]:
    x_train, x_test, y_train, y_test = train_test_split(
        df["review"],
        df["sentiment"],
        test_size=0.2,
        random_state=42,
        stratify=df["sentiment"],
    )

    vectorizer = TfidfVectorizer(max_features=5000)
    x_train_vec = vectorizer.fit_transform(x_train)
    x_test_vec = vectorizer.transform(x_test)

    model = LogisticRegression(max_iter=1000)
    model.fit(x_train_vec, y_train)
    preds = model.predict(x_test_vec)

    print(f"Accuracy: {accuracy_score(y_test, preds):.4f}")
    print("Classification Report:")
    print(classification_report(y_test, preds))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, preds))

    return vectorizer, model


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")
    try:
        df = pd.read_csv(DATASET_PATH)
    except Exception:
        # Fallback for malformed or very large quoted rows.
        df = pd.read_csv(DATASET_PATH, engine="python", on_bad_lines="skip")
    df = clean_dataset(df)
    df = preprocess_text(df)
    vectorizer, model = train_and_evaluate(df)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, MODELS_DIR / "vectorizer.pkl")
    joblib.dump(model, MODELS_DIR / "model.pkl")
    print(f"Saved vectorizer and model to {MODELS_DIR}")


if __name__ == "__main__":
    main()
