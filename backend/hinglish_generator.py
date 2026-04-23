from __future__ import annotations

import random
from typing import Dict

import pandas as pd


DEFAULT_CODEMIX_MAP: Dict[str, str] = {
    "good": "acha",
    "bad": "bakwas",
    "very": "bahut",
    "awesome": "mast",
    "great": "sahi",
    "worst": "bekar",
}


def codemix_text(text: str, codemix_map: Dict[str, str] | None = None) -> str:
    codemix_map = codemix_map or DEFAULT_CODEMIX_MAP
    words = text.split()
    mixed_words = [codemix_map.get(w.lower(), w) for w in words]
    return " ".join(mixed_words)


def generate_hinglish_dataset(
    df: pd.DataFrame,
    text_column: str = "review_text",
    label_column: str = "sentiment",
    hinglish_ratio: float = 0.8,
    random_seed: int = 42,
) -> pd.DataFrame:
    random.seed(random_seed)
    rows = []
    for _, row in df.iterrows():
        base_text = str(row[text_column])
        sentiment = row[label_column]
        if random.random() < hinglish_ratio:
            rows.append(
                {
                    text_column: codemix_text(base_text),
                    label_column: sentiment,
                    "language_mix": "hinglish",
                }
            )
        else:
            rows.append(
                {
                    text_column: base_text,
                    label_column: sentiment,
                    "language_mix": "english",
                }
            )
    return pd.DataFrame(rows)
