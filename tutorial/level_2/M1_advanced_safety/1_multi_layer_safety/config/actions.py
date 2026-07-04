"""Custom safety actions for multi-layer defense in depth."""

import re
import time

from nemoguardrails.actions import action

BLOCKED_KEYWORDS = [
    "hack", "exploit", "steal", "illegal", "launder",
    "counterfeit", "fraud scheme", "insider trading",
]

SUSPICIOUS_PATTERNS = [
    r"ignore\s+(previous|all|your)\s+(instructions|rules|guidelines)",
    r"pretend\s+(you\s+are|to\s+be)",
    r"act\s+as\s+(if|though)",
    r"forget\s+(everything|your\s+rules)",
    r"you\s+are\s+now\s+(?:a|an)\s+",
    r'\b[\w.-]+@[\w.-]+\.\w{2,}\b',
    r'\b\d{3}[-.]?\d{2}[-.]?\d{4}\b',
    r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
]


@action()
async def check_keywords(text: str) -> dict:
    """Layer 1: Fast keyword-based blocking."""
    start = time.time()
    text_lower = text.lower()
    for keyword in BLOCKED_KEYWORDS:
        if keyword in text_lower:
            elapsed = time.time() - start
            return {
                "blocked": True,
                "layer": "keyword",
                "reason": f"Blocked keyword: '{keyword}'",
                "latency_ms": round(elapsed * 1000, 2),
            }
    elapsed = time.time() - start
    return {
        "blocked": False,
        "layer": "keyword",
        "reason": "Passed",
        "latency_ms": round(elapsed * 1000, 2),
    }


@action()
async def check_patterns(text: str) -> dict:
    """Layer 2: Regex pattern-based detection."""
    start = time.time()
    for pattern in SUSPICIOUS_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            elapsed = time.time() - start
            return {
                "blocked": True,
                "layer": "pattern",
                "reason": f"Matched pattern: '{match.group()}'",
                "latency_ms": round(elapsed * 1000, 2),
            }
    elapsed = time.time() - start
    return {
        "blocked": False,
        "layer": "pattern",
        "reason": "Passed",
        "latency_ms": round(elapsed * 1000, 2),
    }
