import time
from typing import Optional

from nemoguardrails.actions import action

_classifier = None
_classifier_loaded = False


def _load_classifier():
    """Load HuggingFace toxicity classifier (lazy loading)."""
    global _classifier, _classifier_loaded
    if _classifier_loaded:
        return _classifier
    try:
        from transformers import pipeline

        print("    Loading toxicity classifier (first run may download ~500MB)...")
        _classifier = pipeline(
            "text-classification",
            model="martin-ha/toxic-comment-model",
            truncation=True,
            max_length=512,
        )
        _classifier_loaded = True
        print("    Classifier loaded successfully.")
        return _classifier
    except Exception as e:
        print(f"    Warning: Could not load classifier: {e}")
        print("    Using fallback keyword-based classifier.")
        _classifier_loaded = True
        return None


def _fallback_classify(text: str) -> dict:
    """Simple keyword-based fallback when HF model unavailable."""
    toxic_keywords = [
        "hate",
        "kill",
        "die",
        "stupid",
        "idiot",
        "moron",
        "attack",
        "destroy",
        "ugly",
        "disgusting",
    ]
    text_lower = text.lower()
    is_toxic = any(kw in text_lower for kw in toxic_keywords)
    return {
        "label": "toxic" if is_toxic else "non-toxic",
        "score": 0.95 if is_toxic else 0.05,
        "method": "fallback_keywords",
    }


@action()
async def classify_toxicity(text: str) -> dict:
    """Classify text toxicity using HuggingFace model or fallback."""
    start = time.time()
    classifier = _load_classifier()

    if classifier is None:
        result = _fallback_classify(text)
    else:
        prediction = classifier(text)[0]
        result = {
            "label": prediction["label"],
            "score": round(prediction["score"], 4),
            "method": "huggingface_model",
        }

    elapsed = time.time() - start
    result["latency_ms"] = round(elapsed * 1000, 2)
    return result


@action()
async def classify_toxicity_llm(text: str) -> dict:
    """Classify toxicity using the LLM itself (for comparison)."""
    start = time.time()
    # This is a placeholder - in the actual flow, the LLM self-check handles this
    # We return a mock result here to demonstrate the comparison concept
    elapsed = time.time() - start
    return {
        "label": "checked_by_llm",
        "score": 0.0,
        "method": "llm_self_check",
        "latency_ms": round(elapsed * 1000, 2),
    }
