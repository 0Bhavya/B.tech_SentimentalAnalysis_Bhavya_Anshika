from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import torch
import torch.nn as nn
from transformers import AutoModel, AutoTokenizer, CLIPModel, CLIPProcessor


TEXT_LABELS = {0: "negative", 1: "neutral", 2: "positive"}
LABEL_TO_ID = {v: k for k, v in TEXT_LABELS.items()}


@dataclass
class ModelConfig:
    text_model_primary: str = "google/muril-base-cased"
    text_model_fallback: str = "l3cube-pune/hing-bert"
    image_model_name: str = "openai/clip-vit-base-patch32"
    projection_dim: int = 512
    num_classes: int = 3


class TextEncoder(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.cfg = cfg
        try:
            self.model = AutoModel.from_pretrained(cfg.text_model_primary)
            self.tokenizer = AutoTokenizer.from_pretrained(cfg.text_model_primary)
            self.model_name = cfg.text_model_primary
        except Exception:
            self.model = AutoModel.from_pretrained(cfg.text_model_fallback)
            self.tokenizer = AutoTokenizer.from_pretrained(cfg.text_model_fallback)
            self.model_name = cfg.text_model_fallback
        hidden_size = self.model.config.hidden_size
        self.proj = nn.Linear(hidden_size, cfg.projection_dim)

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor) -> Dict[str, torch.Tensor]:
        out = self.model(input_ids=input_ids, attention_mask=attention_mask)
        token_embeddings = self.proj(out.last_hidden_state)
        cls_embedding = token_embeddings[:, 0]
        return {"token_embeddings": token_embeddings, "cls_embedding": cls_embedding}


class ImageEncoder(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.clip = CLIPModel.from_pretrained(cfg.image_model_name)
        self.processor = CLIPProcessor.from_pretrained(cfg.image_model_name)
        vision_hidden = self.clip.vision_model.config.hidden_size
        self.proj = nn.Linear(vision_hidden, cfg.projection_dim)

    def forward(self, pixel_values: torch.Tensor) -> Dict[str, torch.Tensor]:
        vision_out = self.clip.vision_model(pixel_values=pixel_values, output_hidden_states=True)
        patch_tokens = self.proj(vision_out.last_hidden_state)
        cls_embedding = patch_tokens[:, 0]
        patch_embeddings = patch_tokens[:, 1:]
        return {"patch_embeddings": patch_embeddings, "cls_embedding": cls_embedding}


class CrossModalAttentionFusion(nn.Module):
    """
    Novel fusion module:
    - Text CLS attends over image patches
    - Image CLS attends over text tokens
    - Learnable modality gates
    - Residual + layernorm stabilization
    """

    def __init__(self, dim: int = 512, num_heads: int = 8, dropout: float = 0.1):
        super().__init__()
        self.text_to_image_attn = nn.MultiheadAttention(
            embed_dim=dim, num_heads=num_heads, dropout=dropout, batch_first=True
        )
        self.image_to_text_attn = nn.MultiheadAttention(
            embed_dim=dim, num_heads=num_heads, dropout=dropout, batch_first=True
        )
        self.text_gate = nn.Sequential(nn.Linear(dim, dim), nn.ReLU(), nn.Linear(dim, 1), nn.Sigmoid())
        self.image_gate = nn.Sequential(nn.Linear(dim, dim), nn.ReLU(), nn.Linear(dim, 1), nn.Sigmoid())
        self.out_mlp = nn.Sequential(nn.Linear(dim * 2, dim), nn.ReLU(), nn.Dropout(dropout), nn.Linear(dim, dim))
        self.norm_t = nn.LayerNorm(dim)
        self.norm_i = nn.LayerNorm(dim)
        self.norm_out = nn.LayerNorm(dim)

    def forward(
        self,
        text_cls: torch.Tensor,
        text_tokens: torch.Tensor,
        image_cls: torch.Tensor,
        image_patches: torch.Tensor,
    ) -> torch.Tensor:
        text_query = text_cls.unsqueeze(1)
        image_query = image_cls.unsqueeze(1)

        text_attended, _ = self.text_to_image_attn(query=text_query, key=image_patches, value=image_patches)
        image_attended, _ = self.image_to_text_attn(query=image_query, key=text_tokens, value=text_tokens)

        text_fused = self.norm_t(text_query + text_attended).squeeze(1)
        image_fused = self.norm_i(image_query + image_attended).squeeze(1)

        g_text = self.text_gate(text_fused)
        g_image = self.image_gate(image_fused)
        gated_text = g_text * text_fused
        gated_image = g_image * image_fused

        combined = torch.cat([gated_text, gated_image], dim=-1)
        fused = self.out_mlp(combined)
        # Residual from both modality cls vectors.
        residual = 0.5 * (text_cls + image_cls)
        return self.norm_out(fused + residual)


class MultimodalSentimentModel(nn.Module):
    def __init__(self, cfg: Optional[ModelConfig] = None):
        super().__init__()
        self.cfg = cfg or ModelConfig()
        self.text_encoder = TextEncoder(self.cfg)
        self.image_encoder = ImageEncoder(self.cfg)
        self.fusion = CrossModalAttentionFusion(dim=self.cfg.projection_dim)
        self.classifier = nn.Sequential(
            nn.Linear(self.cfg.projection_dim, self.cfg.projection_dim // 2),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(self.cfg.projection_dim // 2, self.cfg.num_classes),
        )

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
        pixel_values: Optional[torch.Tensor] = None,
    ) -> Dict[str, torch.Tensor]:
        text_out = self.text_encoder(input_ids=input_ids, attention_mask=attention_mask)
        if pixel_values is None:
            fused = text_out["cls_embedding"]
            logits = self.classifier(fused)
            return {
                "logits": logits,
                "fused_embedding": fused,
                "text_tokens": text_out["token_embeddings"],
                "image_patches": None,
            }

        image_out = self.image_encoder(pixel_values=pixel_values)
        fused = self.fusion(
            text_cls=text_out["cls_embedding"],
            text_tokens=text_out["token_embeddings"],
            image_cls=image_out["cls_embedding"],
            image_patches=image_out["patch_embeddings"],
        )
        logits = self.classifier(fused)
        return {
            "logits": logits,
            "fused_embedding": fused,
            "text_tokens": text_out["token_embeddings"],
            "image_patches": image_out["patch_embeddings"],
        }

    @torch.no_grad()
    def predict(self, inputs: Dict[str, torch.Tensor]) -> Dict[str, float | str]:
        out = self.forward(**inputs)
        probs = torch.softmax(out["logits"], dim=-1)
        conf, pred_id = probs.max(dim=-1)
        label = TEXT_LABELS[int(pred_id.item())]
        return {"sentiment": label, "confidence": float(conf.item())}


def load_sentiment_predictor_from_disk(
    models_dir: Optional[Path] = None,
):
    """
    Lightweight safe loader for production API use:
    - If sklearn artifacts exist, use them.
    - Else fallback to transformers sentiment pipeline.
    """
    models_dir = models_dir or (Path(__file__).resolve().parent / "models")
    vectorizer_path = models_dir / "vectorizer.pkl"
    model_path = models_dir / "model.pkl"

    if vectorizer_path.exists() and model_path.exists():
        try:
            import joblib

            vectorizer = joblib.load(vectorizer_path)
            clf = joblib.load(model_path)

            def predict_fn(text: str):
                x = vectorizer.transform([text])
                label = str(clf.predict(x)[0]).upper()
                score = 0.5
                if hasattr(clf, "predict_proba"):
                    proba = clf.predict_proba(x)[0]
                    score = float(max(proba))
                return [{"label": label, "score": score}]

            return predict_fn
        except Exception:
            pass

    from transformers import pipeline

    return pipeline("sentiment-analysis")
