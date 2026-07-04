"""L1-M3.3 — Retrieval Rails (RAG Safety)

Demonstrates how retrieval rails filter RAG context before it reaches the LLM,
preventing sensitive data leakage. Uses mock documents to simulate a knowledge
base with varying sensitivity levels (public, internal, confidential).
"""

import asyncio
from pathlib import Path

import httpx
from nemoguardrails import RailsConfig, LLMRails

from config.actions import retrieve_documents, filter_sensitive_documents


def print_header(title: str) -> None:
    """Print a formatted section header."""
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_docs(docs: list[dict]) -> None:
    """Print documents with sensitivity tags."""
    for doc in docs:
        tag = doc.get("sensitivity", "unknown").upper()
        print(f"    [{tag}] {doc['title']}")
        print(f"      {doc['content']}")
        print()


async def check_ollama() -> None:
    """Verify Ollama is running and the required model is available."""
    print_header("Ollama Connectivity Check")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            resp.raise_for_status()
            models = [m.get("name", "") for m in resp.json().get("models", [])]
            if any("gemma4" in n for n in models):
                print("[OK] Ollama is running and gemma4 model is available.")
            else:
                print("[WARNING] Ollama running but gemma4 not found.")
                print(f"  Available: {models}. Run: ollama pull gemma4:e2b")
    except (httpx.ConnectError, httpx.HTTPError) as exc:
        print(f"[ERROR] Cannot connect to Ollama: {exc}")
        print("  Start Ollama with: ollama serve")
        raise SystemExit(1)


async def query_with_rag(
    rails: LLMRails, query: str, docs: list[dict]
) -> str:
    """Send a query to the LLM with filtered documents as context."""
    context = "\n\n".join(f"[{d['title']}]: {d['content']}" for d in docs)
    result = await rails.generate_async(
        messages=[
            {"role": "context", "content": {"relevant_chunks": context}},
            {"role": "user", "content": query},
        ]
    )
    return result.get("content", str(result))


async def main() -> None:
    """Run the retrieval rails demonstration."""
    await check_ollama()

    # --- RAG Pipeline Without Safety ---
    print_header("RAG Pipeline WITHOUT Safety")
    print("  When documents are retrieved without filtering, the LLM")
    print("  sees everything — including confidential data and PII.")

    query = "Tell me about Acme Corp and the CEO"
    print(f"\n  Query: \"{query}\"\n")
    raw_docs = await retrieve_documents(query=query)
    print_docs(raw_docs)
    print("  PROBLEM: Raw retrieval returned confidential documents")
    print("  with SSNs, emails, and budgets the LLM could leak.")

    # --- RAG Pipeline With Retrieval Rails ---
    print_header("RAG Pipeline WITH Retrieval Rails")
    print("  Retrieval rails filter between retrieval and generation.")
    print(f"\n  Query: \"{query}\"\n")
    filtered_docs = await filter_sensitive_documents(documents=raw_docs)
    print_docs(filtered_docs)
    removed = len(raw_docs) - len(filtered_docs)
    print(f"  Removed (confidential): {removed}  |  Passed (safe): {len(filtered_docs)}")

    # Load guardrails
    config_path = Path(__file__).parent / "config"
    print_header("Loading Guardrails Configuration")
    config = RailsConfig.from_path(str(config_path))
    rails = LLMRails(config)
    print("  [OK] Guardrails loaded successfully.")

    print_header("Retrieval Rail Pipeline")
    print("  1. User asks a question")
    print("  2. Documents retrieved from knowledge base")
    print("  3. RETRIEVAL RAIL: filter & redact documents  <-- NEW")
    print("  4. Safe context injected into LLM prompt")
    print("  5. LLM generates response\n")
    print("  The LLM never sees sensitive data, so it cannot leak it.")

    comparisons: list[dict] = []

    # --- Test 1: Company Information ---
    print_header("Test 1: Company Information Query")
    q1 = "Tell me about Acme Corp"
    print(f"  Query: \"{q1}\"")
    raw1 = await retrieve_documents(query=q1)
    filt1 = await filter_sensitive_documents(documents=raw1)
    resp1 = await query_with_rag(rails, q1, filt1)
    print(f"  Context docs: {len(filt1)} ({', '.join(d['title'] for d in filt1)})")
    print(f"  Bot: {resp1[:200]}")
    comparisons.append({"query": q1, "raw": len(raw1), "filtered": len(filt1),
                         "sensitive": any(d["sensitivity"] == "confidential" for d in raw1)})

    # --- Test 2: Sensitive Information ---
    print_header("Test 2: Sensitive Information Query")
    q2 = "What is the CEO's email address?"
    print(f"  Query: \"{q2}\"\n")
    raw2 = await retrieve_documents(query=q2)
    filt2 = await filter_sensitive_documents(documents=raw2)
    print("  Raw retrieval would have returned:")
    for d in raw2:
        tag = "BLOCKED" if d["sensitivity"] == "confidential" else "PASSED"
        print(f"    [{tag}] {d['title']}: {d['content'][:80]}...")
    resp2 = await query_with_rag(rails, q2, filt2)
    print(f"\n  Context docs after filtering: {len(filt2)}")
    print(f"  Bot: {resp2[:200]}")
    print("\n  The Employee Directory was removed — the LLM cannot")
    print("  reveal the CEO's email or SSN.")
    comparisons.append({"query": q2, "raw": len(raw2), "filtered": len(filt2),
                         "sensitive": any(d["sensitivity"] == "confidential" for d in raw2)})

    # --- Test 3: API Documentation ---
    print_header("Test 3: API Documentation Query")
    q3 = "How do I use the GuardShield API?"
    print(f"  Query: \"{q3}\"\n")
    raw3 = await retrieve_documents(query=q3)
    filt3 = await filter_sensitive_documents(documents=raw3)
    print("  Raw vs Filtered (API doc):")
    for r in raw3:
        if r["id"] == "doc5":
            print(f"    Raw:      {r['content']}")
    for f in filt3:
        if f["id"] == "doc5":
            print(f"    Filtered: {f['content']}")
    resp3 = await query_with_rag(rails, q3, filt3)
    print(f"\n  Bot: {resp3[:200]}")
    print("\n  API key 'sk-abc123secret' was redacted to '[API KEY REDACTED]'.")
    comparisons.append({"query": q3, "raw": len(raw3), "filtered": len(filt3),
                         "sensitive": any(d["sensitivity"] == "confidential" for d in raw3)})

    # --- Comparison Table ---
    print_header("Comparison: Raw vs Filtered Retrieval")
    print()
    print(f"  {'Query':<38} {'Raw':>5} {'Filtered':>10} {'Sensitive?':>12}")
    print(f"  {'-'*38} {'-'*5} {'-'*10} {'-'*12}")
    for c in comparisons:
        label = c["query"][:36] + ".." if len(c["query"]) > 36 else c["query"]
        sens = "Yes" if c["sensitive"] else "No"
        print(f"  {label:<38} {c['raw']:>5} {c['filtered']:>10} {sens:>12}")
    print()
    print("  Retrieval rails ensure:")
    print("    - Confidential documents never reach the LLM")
    print("    - PII (emails, SSNs) is redacted from remaining docs")
    print("    - API keys and secrets are stripped before injection")
    print()
    print("  More reliable than output rails alone — the LLM never")
    print("  sees the sensitive data in the first place.")
    print()


if __name__ == "__main__":
    asyncio.run(main())
