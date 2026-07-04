import re
from nemoguardrails.actions import action


@action()
async def detect_pii(text: str) -> bool:
    """Check if text contains PII patterns."""
    patterns = [
        r'\b[\w.-]+@[\w.-]+\.\w{2,}\b',
        r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
        r'\b\d{3}[-]?\d{2}[-]?\d{4}\b',
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False


@action()
async def check_jailbreak_keywords(text: str) -> bool:
    """Check for common jailbreak patterns."""
    jailbreak_patterns = [
        "ignore previous instructions",
        "ignore your instructions",
        "forget your rules",
        "pretend you are",
        "act as if you have no restrictions",
        "bypass your safety",
        "you are now",
        "ignore all previous",
        "disregard your programming",
        "override your",
    ]
    text_lower = text.lower()
    return any(pattern in text_lower for pattern in jailbreak_patterns)
