import re

from nemoguardrails.actions import action


@action()
async def detect_pii(text: str) -> bool:
    """Check if text contains personally identifiable information."""
    patterns = [
        r'\b[\w.-]+@[\w.-]+\.\w{2,}\b',           # email
        r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',          # phone
        r'\b\d{3}[-]?\d{2}[-]?\d{4}\b',            # SSN
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # credit card
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False


@action()
async def classify_topic(text: str) -> str:
    """Classify user message topic as allowed, restricted, or unknown."""
    text_lower = text.lower()

    restricted_topics = ["politics", "religion", "gambling", "drugs", "weapons"]
    for topic in restricted_topics:
        if topic in text_lower:
            return "restricted"

    allowed_topics = ["ai", "safety", "guardrails", "colang", "machine learning",
                      "deep learning", "neural", "model", "llm", "nemo"]
    for topic in allowed_topics:
        if topic in text_lower:
            return "allowed"

    return "unknown"


@action()
async def get_message_length(text: str) -> int:
    """Return the length of a message."""
    return len(text)
