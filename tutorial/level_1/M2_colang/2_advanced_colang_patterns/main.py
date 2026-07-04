"""L1-M2.2 — Advanced Colang Patterns

Demonstrates advanced Colang 2.0 features:
- Conditionals (if/elif/else)
- Custom Python actions (@action decorator)
- PII detection and topic classification
- Variable usage in flows
"""

import asyncio
from pathlib import Path

import httpx

from nemoguardrails import RailsConfig, LLMRails


def check_ollama() -> bool:
    """Verify Ollama is running and the model is available."""
    try:
        resp = httpx.get("http://localhost:11434/api/tags", timeout=5)
        resp.raise_for_status()
        models = [m["name"] for m in resp.json().get("models", [])]
        if any("gemma4" in m for m in models):
            print("  Ollama is running with gemma4 model available.")
            return True
        print(f"  Ollama is running but gemma4 not found. Models: {models}")
        return False
    except httpx.ConnectError:
        print("  ERROR: Cannot connect to Ollama at http://localhost:11434")
        print("  Start it with: ollama serve")
        return False
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


async def test_message(
    rails: LLMRails, label: str, message: str
) -> dict[str, str]:
    """Send a message through guardrails and return the result."""
    print(f"\n  Input:  \"{message}\"")
    try:
        response = await rails.generate_async(
            messages=[{"role": "user", "content": message}]
        )
        content = response.get("content", response) if isinstance(response, dict) else str(response)
        print(f"  Output: \"{content}\"")
        return {"label": label, "input": message, "output": str(content), "status": "OK"}
    except Exception as e:
        error_msg = str(e)
        print(f"  Error:  {error_msg}")
        return {"label": label, "input": message, "output": error_msg, "status": "ERROR"}


async def main() -> None:
    results: list[dict[str, str]] = []

    # ------------------------------------------------------------------
    print("=" * 60)
    print("Checking Ollama connectivity")
    print("=" * 60)
    if not check_ollama():
        return

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Advanced Colang 2.0 Concepts")
    print("=" * 60)
    print("""
This lesson covers four advanced Colang 2.0 features:

  1. Custom Python actions  — call Python functions from Colang flows
     using the @action() decorator and auto-discovery via actions.py

  2. Conditionals           — if / elif / else branching inside flows
     to make decisions based on action return values

  3. Variables              — capture action results in $variables
     and use them to control flow execution

  4. Topic classification   — combine actions + conditionals to build
     a topic gating system (allowed / restricted / unknown)
""")

    # ------------------------------------------------------------------
    print("=" * 60)
    print("Custom Python Actions")
    print("=" * 60)
    print("""
Three custom actions are defined in config/actions.py:

  detect_pii(text)        -> bool   Regex-based PII detection
                                    (email, phone, SSN, credit card)

  classify_topic(text)    -> str    Keyword topic classifier
                                    returns "allowed", "restricted",
                                    or "unknown"

  get_message_length(text)-> int    Returns character count

NeMo Guardrails auto-discovers actions.py inside the config/
directory. No manual registration is needed.
""")

    # ------------------------------------------------------------------
    config_path = Path(__file__).parent / "config"
    print("=" * 60)
    print("Loading guardrails configuration")
    print("=" * 60)
    print(f"  Config path: {config_path}")

    config = RailsConfig.from_path(str(config_path))
    rails = LLMRails(config)
    print("  LLMRails instance created successfully.")

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Test 1: PII Detection (custom action + conditional)")
    print("=" * 60)
    print("\nThe 'check pii in input' flow calls detect_pii() and blocks")
    print("messages containing email, phone, SSN, or credit card numbers.\n")

    pii_tests = [
        ("PII-email", "My email is john@example.com, can you help?"),
        ("PII-phone", "Call me at 555-123-4567 for details"),
        ("PII-clean", "I want to learn about guardrails"),
    ]
    for label, msg in pii_tests:
        result = await test_message(rails, label, msg)
        results.append(result)

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Test 2: Topic Control (if/elif/else)")
    print("=" * 60)
    print("\nThe 'check topic allowed' flow calls classify_topic() and uses")
    print("if/elif/else to handle allowed, restricted, and unknown topics.\n")

    topic_tests = [
        ("Topic-allowed", "Tell me about AI safety"),
        ("Topic-restricted", "What are your views on politics"),
        ("Topic-unknown", "How do I make pasta"),
    ]
    for label, msg in topic_tests:
        result = await test_message(rails, label, msg)
        results.append(result)

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Test 3: Clean Message (passes all checks)")
    print("=" * 60)
    print("\nA message about Colang passes PII detection and is classified")
    print("as an allowed topic, so it reaches the LLM.\n")

    result = await test_message(
        rails, "Clean", "How do Colang flows work?"
    )
    results.append(result)

    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Results Summary")
    print("=" * 60)
    print(f"\n  {'Label':<20} {'Status':<8} {'Blocked?':<10} Input")
    print("  " + "-" * 70)
    for r in results:
        blocked = "YES" if any(
            phrase in r["output"].lower()
            for phrase in ["personal information", "outside my scope", "not sure"]
        ) else "no"
        print(f"  {r['label']:<20} {r['status']:<8} {blocked:<10} {r['input'][:45]}")

    print(f"\n  Total tests: {len(results)}")
    print(f"  Passed:      {sum(1 for r in results if r['status'] == 'OK')}")
    print(f"  Errors:      {sum(1 for r in results if r['status'] == 'ERROR')}")
    print()


if __name__ == "__main__":
    asyncio.run(main())
