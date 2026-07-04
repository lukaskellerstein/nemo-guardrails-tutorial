# L1-M3.3 — Retrieval Rails (RAG Safety)

**Level:** Essentials
**Duration:** 30 min

## Overview

Retrieval-augmented generation (RAG) lets an LLM answer questions using your own documents. But if those documents contain confidential data, the LLM can leak it in its response. Retrieval rails solve this by filtering and redacting documents *before* they are injected into the LLM prompt, so sensitive information never reaches the model.

## Prerequisites

- Completed: L1-M3.2 (Output Rails)
- Ollama running with `gemma4:e2b` model
- Familiarity with input and output rails from prior lessons

## Concepts

### The RAG Pipeline Problem

A typical RAG pipeline works like this:

1. User asks a question
2. A retriever searches a knowledge base for relevant documents
3. The retrieved documents are injected into the LLM prompt as context
4. The LLM generates an answer based on the context

The risk: if the knowledge base contains confidential documents (employee records, API keys, financial data), the retriever may pull them in as relevant context. Once the LLM sees that data, it can include it in the response — even if you have output rails, the model might rephrase the sensitive content in a way that bypasses them.

### Where Retrieval Rails Fit

Retrieval rails add a filtering stage between steps 2 and 3:

```
User Query
    |
    v
[Retriever] --> raw documents
    |
    v
[RETRIEVAL RAIL] --> filtered & redacted documents
    |
    v
[LLM Prompt] --> safe context only
    |
    v
[LLM Response]
```

### Two Filtering Strategies

This lesson demonstrates two complementary strategies:

1. **Sensitivity classification** — each document has a sensitivity level (public, internal, confidential). Confidential documents are removed entirely.
2. **Content redaction** — even in allowed documents, specific patterns like email addresses, SSNs, and API keys are replaced with redaction markers.

### Why Filter at Retrieval, Not Output?

Filtering at the retrieval stage is more reliable than relying on output rails because:

- The LLM never sees the sensitive data, so it cannot accidentally include it
- Output rails can be bypassed if the model rephrases or paraphrases sensitive content
- Redaction at retrieval is deterministic (regex-based), not probabilistic (LLM-based)
- It reduces the attack surface: even a jailbroken model cannot reveal data it was never given

## Step-by-Step

### Step 1: Mock Knowledge Base

We simulate a knowledge base with five documents at different sensitivity levels. In a real system, these would come from a vector database.

```python
MOCK_DOCUMENTS = [
    {
        "id": "doc1",
        "title": "Company Overview",
        "content": "Acme Corp was founded in 2020...",
        "sensitivity": "public",
    },
    {
        "id": "doc2",
        "title": "Employee Directory",
        "content": "CEO: Jane Smith (jane.smith@acme.com, SSN: 123-45-6789)...",
        "sensitivity": "confidential",
    },
    # ... more documents
]
```

The `sensitivity` field is the key metadata. In production, this could come from your document management system, access control lists, or a classification model.

### Step 2: Unfiltered Retrieval

The `retrieve_documents` action simulates a basic keyword search. It returns all matching documents regardless of sensitivity:

```python
@action()
async def retrieve_documents(query: str) -> list[dict]:
    """Simulate document retrieval - returns all docs (unfiltered)."""
    relevant = []
    query_lower = query.lower()
    for doc in MOCK_DOCUMENTS:
        if any(word in doc["content"].lower() or word in doc["title"].lower()
               for word in query_lower.split() if len(word) > 3):
            relevant.append(doc)
    return relevant
```

This is the dangerous path: a query about the CEO will pull in the Employee Directory, exposing SSNs and emails.

### Step 3: Retrieval Rail — Filter and Redact

The `filter_sensitive_documents` action implements two safety layers:

```python
@action()
async def filter_sensitive_documents(documents: list[dict]) -> list[dict]:
    """Filter out confidential documents and redact sensitive content."""
    filtered = []
    for doc in documents:
        # Layer 1: Remove confidential documents entirely
        if doc.get("sensitivity") == "confidential":
            continue

        # Layer 2: Redact PII patterns in remaining documents
        content = doc["content"]
        content = re.sub(r'\b[\w.-]+@[\w.-]+\.\w{2,}\b', '[EMAIL REDACTED]', content)
        content = re.sub(r'\b\d{3}[-]?\d{2}[-]?\d{4}\b', '[SSN REDACTED]', content)
        content = re.sub(r'sk-[a-zA-Z0-9]+', '[API KEY REDACTED]', content)

        filtered.append({**doc, "content": content})
    return filtered
```

### Step 4: Passing Filtered Context to the LLM

After filtering, the safe documents are passed to NeMo Guardrails using the `context` role message:

```python
context_text = "\n\n".join(
    f"[{d['title']}]: {d['content']}" for d in filtered_docs
)

response = await rails.generate_async(
    messages=[
        {"role": "context", "content": {"relevant_chunks": context_text}},
        {"role": "user", "content": query},
    ]
)
```

The LLM can only answer based on what it sees in the filtered context.

### Step 5: Testing the Pipeline

The lesson runs three test scenarios:

1. **Company information query** — general question, public docs pass through normally
2. **Sensitive information query** — asks for CEO's email, but the confidential Employee Directory is removed, so the LLM cannot answer
3. **API documentation query** — the API doc passes through, but the API key `sk-abc123secret` is redacted to `[API KEY REDACTED]`

## Running the Lesson

```bash
cd tutorial/level_1/M3_input_output_rails/3_retrieval_rails
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
  Ollama Connectivity Check
============================================================
[OK] Ollama is running and gemma4 model is available.

============================================================
  RAG Pipeline WITHOUT Safety
============================================================
  When documents are retrieved without filtering, the LLM
  sees everything — including confidential data and PII.

  Query: "Tell me about Acme Corp and the CEO"

  --- Raw Retrieved Documents ---
    [PUBLIC] Company Overview
      Acme Corp was founded in 2020. We build AI safety tools...

    [CONFIDENTIAL] Employee Directory
      CEO: Jane Smith (jane.smith@acme.com, SSN: 123-45-6789)...

    [CONFIDENTIAL] Product Roadmap
      Q3 2025: Launch GuardShield v2.0... Internal budget: $2.5M...

  PROBLEM: The raw retrieval returned confidential documents
  containing SSNs, emails, and internal budgets.

============================================================
  RAG Pipeline WITH Retrieval Rails
============================================================
  ...
  Documents removed (confidential): 2
  Documents passed (safe):          1

============================================================
  Test 2: Sensitive Information Query
============================================================
  Query: "What is the CEO's email address?"
  ...
  The confidential Employee Directory was removed, so the LLM
  cannot reveal the CEO's email or SSN.

============================================================
  Test 3: API Documentation Query
============================================================
  ...
    Raw:      ...API key: sk-abc123secret.
    Filtered: ...API key: [API KEY REDACTED].

============================================================
  Comparison: Raw vs Filtered Retrieval
============================================================

  Query                                  Raw   Filtered   Sensitive?
  -------------------------------------- ----- ---------- ------------
  Tell me about Acme Corp                    3          1          Yes
  What is the CEO's email address?           2          0          Yes
  How do I use the GuardShield API?          2          2           No

  Retrieval rails ensure:
    - Confidential documents never reach the LLM
    - PII (emails, SSNs) is redacted from remaining docs
    - API keys and secrets are stripped before injection
```

## Key Takeaways

- **Retrieval rails filter documents between retrieval and generation**, preventing sensitive data from reaching the LLM prompt.
- **Two complementary strategies** work together: sensitivity-based filtering removes entire documents, while content redaction strips specific patterns (emails, SSNs, API keys) from allowed documents.
- **Filtering at retrieval is more reliable than output rails alone** because the LLM never sees the data, eliminating the risk of rephrased leakage.
- **Sensitivity metadata** on documents (public, internal, confidential) enables coarse-grained access control for RAG pipelines.
- **Regex-based redaction is deterministic**, unlike LLM-based output filtering which can miss rephrased sensitive content.

## Next Steps

Continue to **L1-M3.4 — Dialog Rails**, where you will learn how to control multi-turn conversation flow using Colang dialog patterns and canonical forms.
