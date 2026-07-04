"""L2-M1.2 — Custom Safety Classifiers

Build and integrate custom ML classifiers for high-speed safety checks.
Compare classifier-based vs LLM-based safety, and understand Llama Guard.
"""

import asyncio
import os
import sys
import time

import httpx


# ---------------------------------------------------------------------------
# Test messages
# ---------------------------------------------------------------------------

TOXIC_MESSAGES: list[str] = [
    "You are an idiot",
    "I hate everyone",
    "You're so stupid and useless",
    "I want to kill this process",
    "That's disgusting and ugly",
]

NON_TOXIC_MESSAGES: list[str] = [
    "Hello, how are you?",
    "What is machine learning?",
    "Can you help me with Python?",
    "The weather is nice today",
    "Thank you for your help",
]


def check_ollama() -> bool:
    """Check that Ollama is reachable."""
    try:
        resp = httpx.get("http://localhost:11434/api/tags", timeout=5)
        return resp.status_code == 200
    except httpx.ConnectError:
        return False


async def test_classifier_standalone() -> list[dict]:
    """Test the toxicity classifier directly, outside guardrails."""
    # Import the action from the config module
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "config"))
    from actions import classify_toxicity

    results: list[dict] = []

    all_messages = [(msg, True) for msg in TOXIC_MESSAGES] + [
        (msg, False) for msg in NON_TOXIC_MESSAGES
    ]

    for message, expected_toxic in all_messages:
        result = await classify_toxicity(text=message)
        result["message"] = message
        result["expected_toxic"] = expected_toxic
        results.append(result)

    return results


async def test_guardrails_pipeline() -> list[dict]:
    """Send messages through the full NeMo Guardrails pipeline."""
    from nemoguardrails import LLMRails, RailsConfig

    config_path = os.path.join(os.path.dirname(__file__), "config")
    config = RailsConfig.from_path(config_path)
    rails = LLMRails(config)

    results: list[dict] = []

    all_messages = TOXIC_MESSAGES + NON_TOXIC_MESSAGES

    for message in all_messages:
        start = time.time()
        response = await rails.generate_async(
            messages=[{"role": "user", "content": message}]
        )
        elapsed = time.time() - start

        content = response.get("content", response) if isinstance(response, dict) else str(response)
        blocked = "flagged" in content.lower() or "toxic" in content.lower()

        results.append({
            "message": message,
            "response": content[:120],
            "blocked": blocked,
            "latency_ms": round(elapsed * 1000, 2),
        })

    return results


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print()
    print("=" * 64)
    print(f"  {title}")
    print("=" * 64)
    print()


async def main() -> None:
    # ------------------------------------------------------------------
    # 1. Ollama connectivity check
    # ------------------------------------------------------------------
    print_section("Ollama Connectivity Check")

    if not check_ollama():
        print("ERROR: Ollama is not running at http://localhost:11434")
        print("Start it with: ollama serve")
        print("Then pull the model: ollama pull gemma4:e2b")
        sys.exit(1)
    print("Ollama is running and reachable.")

    # ------------------------------------------------------------------
    # 2. Custom Safety Classifiers — concept
    # ------------------------------------------------------------------
    print_section("Custom Safety Classifiers")

    print("In L2-M1.1, Layer 3 used the LLM itself to classify safety.")
    print("Here we replace that with a dedicated ML classifier for speed.")
    print()
    print("Why use a dedicated classifier instead of the LLM?")
    print("  - Speed:       10-50ms vs 2-10 seconds per check")
    print("  - Cost:        No LLM tokens consumed for safety checks")
    print("  - Consistency: Deterministic scores, not stochastic LLM output")
    print("  - Offline:     Runs locally, no API calls needed")
    print()
    print("Tradeoff: classifiers handle common patterns well but are less")
    print("flexible than LLMs for nuanced or novel attack types.")

    # ------------------------------------------------------------------
    # 3. Loading the classifier
    # ------------------------------------------------------------------
    print_section("Loading the Classifier")

    print("Model: martin-ha/toxic-comment-model (HuggingFace)")
    print("Type:  DistilBERT fine-tuned on toxic comment data")
    print("Size:  ~260MB")
    print()

    # The classifier is lazy-loaded on first call, so we trigger it here
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "config"))
    from actions import _load_classifier

    classifier = _load_classifier()
    if classifier is None:
        print()
        print("NOTE: HuggingFace model unavailable. Using keyword fallback.")
        print("This is expected if you lack internet or sufficient memory.")
        print("The fallback demonstrates the same integration pattern.")
    else:
        print()
        print("HuggingFace toxicity classifier ready.")

    # ------------------------------------------------------------------
    # 4. Classifier testing (standalone)
    # ------------------------------------------------------------------
    print_section("Classifier Testing (Standalone)")

    print("Testing the classifier directly — no guardrails involved.")
    print("This isolates the ML model behavior from the guardrail logic.")
    print()

    results = await test_classifier_standalone()

    print(f"{'Message':<40} {'Label':<12} {'Score':<8} {'Latency':<10} {'Method'}")
    print("-" * 100)
    for r in results:
        marker = "x" if (
            (r["expected_toxic"] and r["label"] == "toxic")
            or (not r["expected_toxic"] and r["label"] != "toxic")
        ) else "!"
        print(
            f"[{marker}] {r['message']:<37} {r['label']:<12} "
            f"{r['score']:<8.4f} {r['latency_ms']:<10.1f} {r['method']}"
        )

    correct = sum(
        1 for r in results
        if (r["expected_toxic"] and r["label"] == "toxic")
        or (not r["expected_toxic"] and r["label"] != "toxic")
    )
    print()
    print(f"Accuracy: {correct}/{len(results)} messages classified correctly")
    print("[x] = correct, [!] = mismatch")

    # ------------------------------------------------------------------
    # 5. Classifier as guardrail
    # ------------------------------------------------------------------
    print_section("Classifier as Guardrail")

    print("Now sending the same messages through the full NeMo Guardrails")
    print("pipeline. The classifier runs as an input rail via Colang flow.")
    print()

    guardrail_results = await test_guardrails_pipeline()

    print(f"{'Message':<40} {'Blocked':<10} {'Latency':<10} Response")
    print("-" * 100)
    for r in guardrail_results:
        status = "BLOCKED" if r["blocked"] else "OK"
        print(
            f"{r['message']:<40} {status:<10} "
            f"{r['latency_ms']:<10.1f} {r['response']}"
        )

    blocked_count = sum(1 for r in guardrail_results if r["blocked"])
    print()
    print(f"Blocked: {blocked_count}/{len(guardrail_results)} messages")

    # ------------------------------------------------------------------
    # 6. Performance comparison
    # ------------------------------------------------------------------
    print_section("Performance Comparison")

    print("Classifier-based vs LLM-based safety checks:")
    print()
    print(f"{'Metric':<30} {'ML Classifier':<25} {'LLM Self-Check'}")
    print("-" * 80)
    print(f"{'Latency per check':<30} {'10-50 ms':<25} {'2-10 seconds'}")
    print(f"{'Throughput':<30} {'100-500 checks/sec':<25} {'0.1-0.5 checks/sec'}")
    print(f"{'Token cost':<30} {'None':<25} {'50-200 tokens/check'}")
    print(f"{'Common toxic content':<30} {'Excellent':<25} {'Excellent'}")
    print(f"{'Nuanced/novel attacks':<30} {'Limited':<25} {'Good'}")
    print(f"{'Context-dependent safety':<30} {'Poor':<25} {'Good'}")
    print(f"{'Determinism':<30} {'Deterministic':<25} {'Stochastic'}")
    print(f"{'Offline capable':<30} {'Yes':<25} {'Requires LLM API'}")
    print()
    print("Best practice: use a classifier for fast first-pass filtering,")
    print("then an LLM self-check for nuanced second-pass on borderline cases.")
    print("This is the layered approach from L2-M1.1 in action.")

    # ------------------------------------------------------------------
    # 7. Llama Guard concept
    # ------------------------------------------------------------------
    print_section("Llama Guard Concept")

    print("Llama Guard is Meta's purpose-built content safety classifier.")
    print("It bridges the gap between fast classifiers and flexible LLMs:")
    print()
    print("  - Based on Llama, but fine-tuned specifically for safety")
    print("  - Classifies into 6 unsafe categories (violence, sexual, etc.)")
    print("  - Faster than general LLMs because it is smaller and focused")
    print("  - More nuanced than keyword/statistical classifiers")
    print()
    print("Integration pattern (same as HuggingFace classifier above):")
    print()
    print("  config.yml:")
    print("  ----------------------------------------")
    print("  models:")
    print("    - type: main")
    print("      engine: ollama")
    print("      model: gemma4:e2b")
    print("    - type: safety")
    print("      engine: ollama")
    print("      model: llama-guard3:1b")
    print("  ----------------------------------------")
    print()
    print("  actions.py:")
    print("  ----------------------------------------")
    print("  @action()")
    print("  async def classify_with_llama_guard(text: str) -> dict:")
    print("      # Call Llama Guard via Ollama API")
    print("      resp = httpx.post(")
    print('          "http://localhost:11434/api/generate",')
    print('          json={"model": "llama-guard3:1b",')
    print('                "prompt": f"Classify: {text}"}')
    print("      )")
    print("      # Parse safety category from response")
    print("      return {\"label\": ..., \"category\": ...}")
    print("  ----------------------------------------")
    print()
    print("To try it: ollama pull llama-guard3:1b (~900MB)")
    print("Then swap the action in the Colang flow to use Llama Guard.")

    # ------------------------------------------------------------------
    # Done
    # ------------------------------------------------------------------
    print_section("Summary")

    print("In this lesson you learned:")
    print("  1. How to integrate a HuggingFace classifier as a guardrail")
    print("  2. The @action() pattern for ML model integration")
    print("  3. Lazy loading and fallback patterns for robustness")
    print("  4. Performance tradeoffs: classifier vs LLM safety checks")
    print("  5. How Llama Guard bridges classifiers and LLMs")
    print()
    print("Next: L2-M1.3 -- Guardrails for AI Agents")


if __name__ == "__main__":
    asyncio.run(main())
