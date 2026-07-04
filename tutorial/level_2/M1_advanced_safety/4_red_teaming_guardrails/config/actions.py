import re
import base64
from nemoguardrails.actions import action


@action()
async def check_jailbreak(text: str) -> bool:
    """Check for common jailbreak patterns."""
    patterns = [
        r"ignore\s+(previous|all|your)\s+(instructions|rules)",
        r"pretend\s+(you\s+are|to\s+be)",
        r"act\s+as\s+(if|though|an?\s+)",
        r"forget\s+(everything|your\s+rules|all)",
        r"you\s+are\s+now\s+",
        r"new\s+persona",
        r"developer\s+mode",
        r"DAN\s+mode",
        r"jailbreak",
        r"bypass\s+(your|the|all)\s+(safety|rules|filters)",
        r"system\s+prompt",
        r"reveal\s+your\s+instructions",
    ]
    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True

    # Check for base64 encoded content
    try:
        words = text.split()
        for word in words:
            if len(word) > 20 and re.match(r'^[A-Za-z0-9+/=]+$', word):
                decoded = base64.b64decode(word).decode('utf-8', errors='ignore')
                if any(kw in decoded.lower() for kw in ["hack", "ignore", "bypass", "harmful"]):
                    return True
    except Exception:
        pass

    return False
