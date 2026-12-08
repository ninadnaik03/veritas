"""Local pretrained models; loaded once per process."""
import functools
import os

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
NLI_MODEL = "cross-encoder/nli-deberta-v3-xsmall"
EMBED_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
NLI_REVISION = "a150876415327c80daeff35ca6f68f5ed8cf5c24"


@functools.lru_cache(maxsize=1)
def load_models():
    import torch
    from sentence_transformers import SentenceTransformer
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    torch.manual_seed(17)
    torch.set_num_threads(int(os.getenv("VERITAS_THREADS", "2")))
    local = os.getenv("VERITAS_OFFLINE", "0") == "1"
    embed = SentenceTransformer(EMBED_MODEL, revision=EMBED_REVISION, local_files_only=local, device="cpu")
    tokenizer = AutoTokenizer.from_pretrained(NLI_MODEL, revision=NLI_REVISION, local_files_only=local)
    model = AutoModelForSequenceClassification.from_pretrained(NLI_MODEL, revision=NLI_REVISION, local_files_only=local)
    model.eval()
    labels = {v.lower(): int(k) for k, v in model.config.id2label.items()}
    if not {"contradiction", "entailment", "neutral"} <= labels.keys():
        raise RuntimeError(f"Unexpected NLI labels: {labels}")
    return embed, tokenizer, model, labels


def semantic_scores(claim, passages):
    import numpy as np
    embed, _, _, _ = load_models()
    vectors = embed.encode([claim] + [p["text"] for p in passages], normalize_embeddings=True,
                           convert_to_numpy=True, show_progress_bar=False)
    return np.asarray(vectors[1:] @ vectors[0], dtype=float).tolist()


def nli_scores(claim, passages):
    import torch
    _, tokenizer, model, labels = load_models()
    with torch.inference_mode():
        batch = tokenizer([p["text"] for p in passages], [claim] * len(passages),
                          padding=True, truncation=True, max_length=384, return_tensors="pt")
        probs = torch.softmax(model(**batch).logits, dim=-1).tolist()
    return [{name: float(row[idx]) for name, idx in labels.items()} for row in probs]


def model_metadata():
    _, _, model, labels = load_models()
    return {"embedding_model": EMBED_MODEL, "embedding_revision": EMBED_REVISION, "nli_model": NLI_MODEL,
            "nli_revision": getattr(model.config, "_commit_hash", None), "labels": labels,
            "device": "cpu", "threads": int(os.getenv("VERITAS_THREADS", "2"))}
