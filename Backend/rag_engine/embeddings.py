"""Unified embedding service — routes to OpenAI text embeddings or CLIP for images."""

from __future__ import annotations

from openai import OpenAI, APIError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from api.config import settings

_openai_client = OpenAI(api_key=settings.openai_api_key)

# Retry configuration for OpenAI API transient errors
_retry_on_openai_error = retry_if_exception_type(APIError)

# ── Text Embeddings (OpenAI) ──────────────────────────────────────────────────

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=_retry_on_openai_error,
    reraise=True,
)
def _embed_batch(texts: list[str], model: str) -> list[list[float]]:
    """Embed a batch with retry logic."""
    response = _openai_client.embeddings.create(input=texts, model=model)
    return [d.embedding for d in response.data]


def embed_texts(texts: list[str], batch_size: int = 100) -> list[list[float]]:
    """Embed a list of strings using OpenAI text-embedding-3-small in batches with retry."""
    all_embeddings: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        batch_embeddings = _embed_batch(batch, settings.openai_embedding_model)
        all_embeddings.extend(batch_embeddings)
    return all_embeddings


def embed_query(text: str) -> list[float]:
    """Embed a single query string."""
    return embed_texts([text])[0]


# ── CLIP Image Embeddings ─────────────────────────────────────────────────────

_clip_model = None
_clip_preprocess = None


def _load_clip():
    global _clip_model, _clip_preprocess
    if _clip_model is None:
        import open_clip
        import torch
        device = "cuda" if __import__("torch").cuda.is_available() else "cpu"
        model_name = settings.clip_model.replace("/", "-")
        _clip_model, _, _clip_preprocess = open_clip.create_model_and_transforms(model_name, pretrained="openai", device=device)
    return _clip_model, _clip_preprocess


def embed_image(image_path: str) -> list[float]:
    """Generate a CLIP embedding for an image file."""
    import torch
    from PIL import Image

    model, preprocess = _load_clip()
    device = next(model.parameters()).device

    image = preprocess(Image.open(image_path)).unsqueeze(0).to(device)
    with torch.no_grad():
        features = model.encode_image(image)
        features = features / features.norm(dim=-1, keepdim=True)  # L2 normalize

    return features.squeeze().cpu().numpy().tolist()


def embed_image_bytes(image_bytes: bytes, suffix: str = ".png") -> list[float]:
    """Generate a CLIP embedding from raw image bytes."""
    import io
    import torch
    from PIL import Image

    model, preprocess = _load_clip()
    device = next(model.parameters()).device

    image = preprocess(Image.open(io.BytesIO(image_bytes))).unsqueeze(0).to(device)
    with torch.no_grad():
        features = model.encode_image(image)
        features = features / features.norm(dim=-1, keepdim=True)

    return features.squeeze().cpu().numpy().tolist()
