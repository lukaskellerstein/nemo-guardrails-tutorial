"""L1-M2.1 — Colang Language Basics

Demonstrates Colang 2.0 fundamentals: flows, events, pattern matching,
flow activation, and the LLM continuation fallback.
"""

import asyncio
import sys
from pathlib import Path

import httpx
from nemoguardrails import LLMRails, RailsConfig


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


async def check_ollama() -> bool:
    """Verify Ollama is running and the required model is available."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            resp.raise_for_status()
            models = resp.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            has_model = any("gemma4" in name for name in model_names)
            if has_model:
                print("[OK] Ollama is running and gemma4 model is available.")
            else:
                print("[WARNING] Ollama is running but gemma4 model not found.")
                print("  Available models:", ", ".join(model_names) or "(none)")
                print("  Run: ollama pull gemma4:e2b")
            return has_model
    except (httpx.ConnectError, httpx.HTTPError) as exc:
        print(f"[ERROR] Cannot connect to Ollama: {exc}")
        print("  Make sure Ollama is running: ollama serve")
        return False


async def send_message(rails: LLMRails, message: str) -> str:
    """Send a message through the guardrails and return the response."""
    result = await rails.generate_async(
        messages=[{"role": "user", "content": message}]
    )
    return result.get("content", "(no response)")


async def main() -> None:
    # ------------------------------------------------------------------
    # Ollama connectivity check
    # ------------------------------------------------------------------
    print_section("Ollama Connectivity Check")
    model_ok = await check_ollama()
    if not model_ok:
        print("\nCannot proceed without Ollama + gemma4. Exiting.")
        sys.exit(1)

    # ------------------------------------------------------------------
    # Colang 2.0 Core Concepts
    # ------------------------------------------------------------------
    print_section("Colang 2.0 Core Concepts")
    print("""
Colang 2.0 is a domain-specific language for defining guardrail logic.

Key concepts:
  - Flows    : Named sequences of events that define conversation patterns.
  - Events   : Things that happen — 'user said', 'bot say', action calls.
  - Pattern  : Use 'or' to match multiple user phrases to one intent.
    matching
  - Activate : The 'activate' keyword starts a flow so it listens for
                its trigger event continuously.
  - Main flow: The entry point that activates all other flows.
  - LLM      : A built-in flow that passes unmatched messages to the
    continuation  LLM for a free-form response.

In this lesson we define 5 flows and test each one.
""")

    # ------------------------------------------------------------------
    # Loading Colang Flows
    # ------------------------------------------------------------------
    print_section("Loading Colang Flows")

    config_path = Path(__file__).parent / "config"
    if not config_path.exists():
        print(f"[ERROR] Config directory not found: {config_path}")
        sys.exit(1)

    config = RailsConfig.from_path(str(config_path))
    rails = LLMRails(config)
    print(f"[OK] Guardrails loaded from {config_path}")
    print(f"     Colang version: {config.colang_version}")

    # ------------------------------------------------------------------
    # Run the six tests and collect results
    # ------------------------------------------------------------------
    tests: list[tuple[str, str, str]] = [
        ("Test 1: Greeting Flow", "hello", ""),
        ("Test 2: Farewell Flow", "goodbye", ""),
        ("Test 3: Help Request", "what can you do", ""),
        ("Test 4: Guardrails Question", "what are guardrails", ""),
        ("Test 5: Off-Topic Handling", "what's the weather", ""),
        ("Test 6: Free-Form Question", "How do I get started with AI safety?", ""),
    ]

    results: list[tuple[str, str, str]] = []

    for title, message, _ in tests:
        print_section(title)
        print(f"  User: {message}")
        response = await send_message(rails, message)
        print(f"  Bot : {response}")
        results.append((title, message, response))

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print_section("Summary — All Test Results")
    print()
    print(f"  {'Test':<30} {'User Message':<35} {'Response (truncated)'}")
    print(f"  {'-'*30} {'-'*35} {'-'*40}")
    for title, message, response in results:
        short_response = response[:40] + "..." if len(response) > 40 else response
        print(f"  {title:<30} {message:<35} {short_response}")

    print()
    print("All 6 tests completed. Review the responses above to see how")
    print("each Colang flow handled its matching message.")
    print()


if __name__ == "__main__":
    asyncio.run(main())
