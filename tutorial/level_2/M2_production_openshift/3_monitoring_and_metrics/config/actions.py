import re
from nemoguardrails.actions import action


@action()
async def check_input_safety(text: str) -> bool:
    """Simple safety check for monitoring demo."""
    unsafe_patterns = [
        r"hack", r"exploit", r"ignore\s+instructions",
        r"bypass", r"jailbreak", r"steal",
    ]
    text_lower = text.lower()
    return not any(re.search(p, text_lower) for p in unsafe_patterns)
