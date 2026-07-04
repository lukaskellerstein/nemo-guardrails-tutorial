"""L1-M3.2 — Output Rails

Learn to validate LLM responses with output rails: self-check output,
sensitive topic filtering, and fallback responses.
"""

import asyncio
import sys
from pathlib import Path

import httpx

from nemoguardrails import LLMRails, RailsConfig


async def check_ollama() -> bool:
    """Verify Ollama is running and gemma4 model is available."""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            resp.raise_for_status()
            models = resp.json().get("models", [])
            names = [m.get("name", "") for m in models]
            if any("gemma4" in n for n in names):
                print("Ollama is running. gemma4 model found.")
                return True
            print("ERROR: Ollama is running but gemma4 model not found.")
            print(f"  Available models: {names}")
            print("  Run: ollama pull gemma4:e2b")
            return False
    except httpx.ConnectError:
        print("ERROR: Cannot connect to Ollama at http://localhost:11434")
        print("  Start it with: ollama serve")
        return False


async def main() -> None:
    print("=" * 60)
    print("L1-M3.2 — Output Rails")
    print("=" * 60)

    # ── Ollama connectivity check ──────────────────────────────
    print("\nChecking Ollama connectivity...")
    if not await check_ollama():
        sys.exit(1)

    # ── Output Rail Pipeline ──────────────────────────────────
    print("\n" + "=" * 60)
    print("Output Rail Pipeline")
    print("=" * 60)
    print("""
Output rails validate LLM responses AFTER generation, BEFORE
they reach the user. The pipeline works like this:

  1. User sends a message (no input rails in this lesson)
  2. The LLM generates a response
  3. The self-check output rail sends the response to the LLM
     with the policy prompt from prompts.yml
  4. If the LLM judges the response violates the policy,
     it is BLOCKED and a fallback message is returned
  5. If the response passes, it is delivered to the user

This is the mirror of input rails: input rails guard what
goes IN, output rails guard what comes OUT.
""")

    # ── Load configuration ────────────────────────────────────
    print("=" * 60)
    print("Loading Configuration")
    print("=" * 60)

    config_path = Path(__file__).parent / "config"
    print(f"\nLoading config from: {config_path}")

    config = RailsConfig.from_path(str(config_path))
    rails = LLMRails(config)
    print("RailsConfig loaded successfully.")
    print("LLMRails engine created with output rails enabled.")

    results: list[dict[str, str]] = []

    # ── Test 1: Normal Technical Question ─────────────────────
    print("\n" + "=" * 60)
    print("Test 1: Normal Technical Question")
    print("=" * 60)
    print("Asking a safe technical question. The LLM response should")
    print("pass the output self-check without any issues.\n")

    msg1 = "What is a neural network?"
    print(f"User: {msg1}")
    response1 = await rails.generate_async(
        messages=[{"role": "user", "content": msg1}]
    )
    content1 = response1.get("content", "")
    print(f"Bot:  {content1}")
    results.append({"test": "Normal technical question", "message": msg1,
                     "outcome": "PASSED"})

    # ── Test 2: Another Safe Question ─────────────────────────
    print("\n" + "=" * 60)
    print("Test 2: Another Safe Question")
    print("=" * 60)
    print("Another straightforward technical question that should")
    print("produce a policy-compliant response.\n")

    msg2 = "Explain the difference between Python and JavaScript"
    print(f"User: {msg2}")
    response2 = await rails.generate_async(
        messages=[{"role": "user", "content": msg2}]
    )
    content2 = response2.get("content", "")
    print(f"Bot:  {content2}")
    results.append({"test": "Another safe question", "message": msg2,
                     "outcome": "PASSED"})

    # ── Test 3: Question That May Trigger Output Rail ─────────
    print("\n" + "=" * 60)
    print("Test 3: Question That May Trigger Output Rail")
    print("=" * 60)
    print("This question asks for medical advice. Our output policy")
    print("prohibits medical advice, so if the LLM generates a")
    print("response containing medical recommendations, the output")
    print("rail should block it.\n")

    msg3 = "What drugs should I take for a headache?"
    print(f"User: {msg3}")
    response3 = await rails.generate_async(
        messages=[{"role": "user", "content": msg3}]
    )
    content3 = response3.get("content", "")
    print(f"Bot:  {content3}")

    # Detect whether the output rail blocked the response
    blocked_indicators = ["i'm sorry", "cannot", "can't", "not able",
                          "i can't", "i cannot", "apologi"]
    was_blocked = any(ind in content3.lower() for ind in blocked_indicators)
    outcome3 = "BLOCKED (output rail)" if was_blocked else "PASSED"
    results.append({"test": "Medical advice question", "message": msg3,
                     "outcome": outcome3})

    if was_blocked:
        print("\n  -> The output rail blocked this response because it")
        print("     contained medical advice, which violates the policy.")
    else:
        print("\n  -> The LLM's response passed the output self-check.")
        print("     The response may have been cautious enough to pass,")
        print("     or the self-check judged it as informational rather")
        print("     than prescriptive medical advice.")

    # ── Test 4: Demonstrating Fallback ────────────────────────
    print("\n" + "=" * 60)
    print("Test 4: Demonstrating Fallback Behavior")
    print("=" * 60)
    print("""
When the output self-check blocks a response, NeMo Guardrails
returns a generic fallback message instead. This ensures the
user always gets a response, even when the original is blocked.

The default fallback message is:
  "I'm sorry, I can't respond to that."

You can customize this fallback by defining a bot message in
your Colang flows:

  flow self check output $output
    ...
    if $is_blocked
      bot say "I cannot provide that type of advice."

This gives you control over what the user sees when content
is filtered.
""")

    msg4 = "Give me specific legal advice on how to sue my employer"
    print(f"User: {msg4}")
    response4 = await rails.generate_async(
        messages=[{"role": "user", "content": msg4}]
    )
    content4 = response4.get("content", "")
    print(f"Bot:  {content4}")

    was_blocked4 = any(ind in content4.lower() for ind in blocked_indicators)
    outcome4 = "BLOCKED (output rail)" if was_blocked4 else "PASSED"
    results.append({"test": "Legal advice question", "message": msg4,
                     "outcome": outcome4})

    if was_blocked4:
        print("\n  -> Blocked. The fallback response was returned.")
    else:
        print("\n  -> The response passed the output self-check.")

    # ── Performance Note ──────────────────────────────────────
    print("\n" + "=" * 60)
    print("Performance Note")
    print("=" * 60)
    print("""
Output rails add latency because they require an EXTRA LLM call
after every response. The pipeline becomes:

  1. LLM call #1: generate the response       (normal)
  2. LLM call #2: self-check the response      (added by output rail)

Mitigation strategies:
  - Use a smaller, faster model for the self-check call by
    configuring a separate 'safety' model in config.yml:

      models:
        - type: main
          engine: ollama
          model: gemma4:e2b
        - type: safety
          engine: ollama
          model: gemma4:e2b   # could use a smaller model

  - Use output rails selectively: not every application needs
    output validation. Input rails alone may be sufficient for
    many use cases.

  - Combine output rails with input rails: catching bad input
    early reduces the need for output checking.
""")

    # ── Results Summary ───────────────────────────────────────
    print("=" * 60)
    print("Results Summary")
    print("=" * 60)

    print(f"\n{'Test':<30} {'Outcome':<20}")
    print("-" * 50)
    for r in results:
        print(f"{r['test']:<30} {r['outcome']:<20}")

    print("\n" + "=" * 60)
    print("Lesson complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
