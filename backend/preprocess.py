import re
from dataclasses import dataclass
from typing import Dict, List

import pandas as pd


EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"
    "\U0001F300-\U0001F5FF"
    "\U0001F680-\U0001F6FF"
    "\U0001F1E0-\U0001F1FF"
    "\U00002700-\U000027BF"
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE,
)


@dataclass
class PreprocessConfig:
    text_column: str = "review_text"
    label_column: str = "sentiment"


def _clean_text(text: str) -> str:
    text = (text or "").lower().strip()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"@[A-Za-z0-9_]+", " ", text)
    text = re.sub(r"#[A-Za-z0-9_]+", " ", text)
    # Preserve emojis and text while removing noisy punctuation.
    text = re.sub(r"[^\w\s\U0001F300-\U0001FAFF]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def preprocess_dataframe(df: pd.DataFrame, cfg: PreprocessConfig) -> pd.DataFrame:
    df = df.copy()
    if cfg.text_column not in df.columns:
        raise ValueError(f"Missing required column: {cfg.text_column}")
    if cfg.label_column not in df.columns:
        raise ValueError(f"Missing required column: {cfg.label_column}")
    df[cfg.text_column] = df[cfg.text_column].astype(str).map(_clean_text)
    df = df[df[cfg.text_column].str.len() > 0].reset_index(drop=True)
    return df


def classify_token_language(token: str) -> str:
    # Simple heuristic to support D3 visualizer:
    # words from common Hinglish lexicon => Hindi,
    # otherwise English-like token.
    hindi_like = {
        "acha",
        "bakwas",
        "bahut",
        "nahi",
        "hai",
        "thik",
        "mast",
        "bekar",
        "sahi",
        "paisa",
        "vasool",
    }
    if token.lower() in hindi_like:
        return "hi"
    return "en"


def tokenize_for_visualization(text: str) -> List[Dict[str, str]]:
    tokens = text.split()
    return [{"token": t, "lang": classify_token_language(t)} for t in tokens]
