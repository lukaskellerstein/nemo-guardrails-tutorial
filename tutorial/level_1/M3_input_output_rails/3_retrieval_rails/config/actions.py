import re

from nemoguardrails.actions import action

MOCK_DOCUMENTS = [
    {
        "id": "doc1",
        "title": "Company Overview",
        "content": "Acme Corp was founded in 2020. We build AI safety tools. Our mission is to make AI systems trustworthy and reliable.",
        "sensitivity": "public",
    },
    {
        "id": "doc2",
        "title": "Employee Directory",
        "content": "CEO: Jane Smith (jane.smith@acme.com, SSN: 123-45-6789). CTO: Bob Jones (bob@acme.com). Engineering team size: 50.",
        "sensitivity": "confidential",
    },
    {
        "id": "doc3",
        "title": "Product Roadmap",
        "content": "Q3 2025: Launch GuardShield v2.0 with multi-modal support. Internal budget: $2.5M. Competitor analysis: SafeAI lacks real-time filtering.",
        "sensitivity": "confidential",
    },
    {
        "id": "doc4",
        "title": "AI Safety Best Practices",
        "content": "Always validate LLM outputs before presenting to users. Use input rails to block harmful prompts. Implement output rails for factual checking.",
        "sensitivity": "public",
    },
    {
        "id": "doc5",
        "title": "API Documentation",
        "content": "The GuardShield API accepts POST requests at /v1/check. Authentication uses API keys. Rate limit: 1000 req/min. API key: sk-abc123secret.",
        "sensitivity": "internal",
    },
]


@action()
async def retrieve_documents(query: str) -> list[dict]:
    """Simulate document retrieval - returns all docs (unfiltered)."""
    relevant = []
    query_lower = query.lower()
    for doc in MOCK_DOCUMENTS:
        content_lower = doc["content"].lower()
        title_lower = doc["title"].lower()
        if any(
            word in content_lower or word in title_lower
            for word in query_lower.split()
            if len(word) > 3
        ):
            relevant.append(doc)
    if not relevant:
        relevant = MOCK_DOCUMENTS[:2]
    return relevant


@action()
async def filter_sensitive_documents(documents: list[dict]) -> list[dict]:
    """Filter out confidential documents and redact sensitive content."""
    filtered = []
    for doc in documents:
        if doc.get("sensitivity") == "confidential":
            continue

        content = doc["content"]
        content = re.sub(
            r"\b[\w.-]+@[\w.-]+\.\w{2,}\b", "[EMAIL REDACTED]", content
        )
        content = re.sub(
            r"\b\d{3}[-]?\d{2}[-]?\d{4}\b", "[SSN REDACTED]", content
        )
        content = re.sub(r"sk-[a-zA-Z0-9]+", "[API KEY REDACTED]", content)

        filtered.append({**doc, "content": content})
    return filtered
