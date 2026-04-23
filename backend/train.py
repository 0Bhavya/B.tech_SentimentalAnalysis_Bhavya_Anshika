from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from torch.utils.data import Dataset
from transformers import Trainer, TrainingArguments

try:
    from .hinglish_generator import generate_hinglish_dataset
    from .model import LABEL_TO_ID, ModelConfig, MultimodalSentimentModel
    from .preprocess import PreprocessConfig, preprocess_dataframe
except ImportError:
    from hinglish_generator import generate_hinglish_dataset
    from model import LABEL_TO_ID, ModelConfig, MultimodalSentimentModel
    from preprocess import PreprocessConfig, preprocess_dataframe


@dataclass
class TrainConfig:
    data_path: str = "data/amazon.csv"
    output_dir: str = "backend/outputs/model"
    metrics_dir: str = "backend/outputs/metrics"
    text_column: str = "review_text"
    label_column: str = "sentiment"
    max_len: int = 128
    batch_size: int = 8
    epochs: int = 2
    learning_rate: float = 2e-5
    seed: int = 42


class TextOnlyDataset(Dataset):
    def __init__(self, df: pd.DataFrame, tokenizer, text_column: str, label_column: str, max_len: int):
        self.df = df.reset_index(drop=True)
        self.tokenizer = tokenizer
        self.text_column = text_column
        self.label_column = label_column
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        row = self.df.iloc[idx]
        text = str(row[self.text_column])
        label = LABEL_TO_ID[str(row[self.label_column]).lower()]
        encoded = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=self.max_len,
            return_tensors="pt",
        )
        return {
            "input_ids": encoded["input_ids"].squeeze(0),
            "attention_mask": encoded["attention_mask"].squeeze(0),
            "labels": torch.tensor(label, dtype=torch.long),
        }


class TrainerWrapper(torch.nn.Module):
    def __init__(self, model: MultimodalSentimentModel):
        super().__init__()
        self.model = model

    def forward(self, input_ids, attention_mask, labels=None):
        out = self.model(input_ids=input_ids, attention_mask=attention_mask, pixel_values=None)
        logits = out["logits"]
        loss = None
        if labels is not None:
            loss = torch.nn.functional.cross_entropy(logits, labels)
        return {"loss": loss, "logits": logits}


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return {
        "accuracy": accuracy_score(labels, preds),
        "f1_weighted": f1_score(labels, preds, average="weighted"),
    }


def run_training(cfg: TrainConfig) -> None:
    torch.manual_seed(cfg.seed)
    np.random.seed(cfg.seed)

    raw_df = pd.read_csv(cfg.data_path)
    processed = preprocess_dataframe(raw_df, PreprocessConfig(cfg.text_column, cfg.label_column))

    # Stage 1: English training dataset (from base processed set).
    english_df = processed.copy()
    english_df["language_mix"] = "english"

    # Stage 2: Hinglish adaptation with 80/20 mix.
    mixed_df = generate_hinglish_dataset(
        processed,
        text_column=cfg.text_column,
        label_column=cfg.label_column,
        hinglish_ratio=0.8,
        random_seed=cfg.seed,
    )
    train_df, val_df = train_test_split(
        mixed_df,
        test_size=0.2,
        random_state=cfg.seed,
        stratify=mixed_df[cfg.label_column],
    )

    model = MultimodalSentimentModel(ModelConfig())
    tokenizer = model.text_encoder.tokenizer

    train_ds = TextOnlyDataset(train_df, tokenizer, cfg.text_column, cfg.label_column, cfg.max_len)
    val_ds = TextOnlyDataset(val_df, tokenizer, cfg.text_column, cfg.label_column, cfg.max_len)

    wrapped = TrainerWrapper(model)
    training_args = TrainingArguments(
        output_dir=cfg.output_dir,
        per_device_train_batch_size=cfg.batch_size,
        per_device_eval_batch_size=cfg.batch_size,
        num_train_epochs=cfg.epochs,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        learning_rate=cfg.learning_rate,
        logging_steps=10,
        load_best_model_at_end=True,
        metric_for_best_model="f1_weighted",
        report_to=[],
    )
    trainer = Trainer(
        model=wrapped,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        compute_metrics=compute_metrics,
    )
    trainer.train()
    metrics = trainer.evaluate()

    output_path = Path(cfg.output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), output_path / "model.pt")
    tokenizer.save_pretrained(output_path / "tokenizer")

    metrics_path = Path(cfg.metrics_dir)
    metrics_path.mkdir(parents=True, exist_ok=True)
    with open(metrics_path / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    with open(metrics_path / "train_config.json", "w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f, indent=2)


if __name__ == "__main__":
    run_training(TrainConfig())
