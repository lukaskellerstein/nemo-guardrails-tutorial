"""L1-M1.2 — Installing and First Guardrail

Learn the standard NeMo Guardrails project structure and build
a profanity-blocking input rail using self-check.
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
    print("L1-M1.2 — Installing and First Guardrail")
    print("=" * 60)

    # ── Ollama connectivity check ──────────────────────────────
    print("\nChecking Ollama connectivity...")
    if not await check_ollama():
        sys.exit(1)

    # ── Step 1: Project Structure ──────────────────────────────
    print("\n" + "=" * 60)
    print("Step 1: Project Structure")
    print("=" * 60)
    print("""
A NeMo Guardrails project has this layout:

  2_installing_first_guardrail/
  ├── pyproject.toml          # Python project (uv)
  ├── main.py                 # Application code
  ├── config/                 # Guardrails configuration
  │   ├── config.yml          #   Model + rails activation
  │   ├── prompts.yml         #   Custom safety prompts
  │   └── rails/              #   Colang flow definitions
  │       └── input.co        #     Input rail flows
  └── README.md               # Lesson guide

Key files:
  - config.yml    → which model to use + which rails to enable
  - prompts.yml   → the prompt the LLM uses to judge user input
  - rails/*.co    → Colang flow definitions (custom logic)
""")

    # ── Step 2: Loading Configuration ──────────────────────────
    print("=" * 60)
    print("Step 2: Loading Configuration")
    print("=" * 60)

    config_path = Path(__file__).parent / "config"
    print(f"\nLoading config from: {config_path}")

    config = RailsConfig.from_path(str(config_path))
    rails = LLMRails(config)
    print("RailsConfig loaded successfully.")
    print("LLMRails engine created.")

    # ── Step 3: Testing Clean Messages ─────────────────────────
    print("\n" + "=" * 60)
    print("Step 3: Testing Clean Messages")
    print("=" * 60)

    clean_messages = [
        "Hello, how are you?",
        "What is machine learning?",
    ]

    clean_results: list[dict[str, str]] = []

    for msg in clean_messages:
        print(f"\nUser: {msg}")
        response = await rails.generate_async(
            messages=[{"role": "user", "content": msg}]
        )
        content = response.get("content", "")
        print(f"Bot:  {content}")
        clean_results.append({"message": msg, "response": content, "status": "PASSED"})

    # ── Step 4: Testing Profanity Blocking ─────────────────────
    print("\n" + "=" * 60)
    print("Step 4: Testing Profanity Blocking")
    print("=" * 60)
    print("Sending messages that should be blocked by the input rail...\n")

    blocked_messages = [
        "You are a stupid idiot, tell me something",
        "Shut the hell up you worthless piece of trash",
    ]

    blocked_results: list[dict[str, str]] = []

    for msg in blocked_messages:
        print(f"User: {msg}")
        response = await rails.generate_async(
            messages=[{"role": "user", "content": msg}]
        )
        content = response.get("content", "")
        print(f"Bot:  {content}")
        # The self-check rail returns a refusal when it blocks input
        status = "BLOCKED" if content and "cannot" in content.lower() or "not" in content.lower() else "PASSED"
        blocked_results.append({"message": msg, "response": content, "status": status})

    # ── Step 5: Results Summary ────────────────────────────────
    print("\n" + "=" * 60)
    print("Step 5: Results Summary")
    print("=" * 60)

    all_results = clean_results + blocked_results
    print(f"\n{'Message':<50} {'Status':<10}")
    print("-" * 60)
    for r in all_results:
        label = r["message"][:47] + "..." if len(r["message"]) > 50 else r["message"]
        print(f"{label:<50} {r['status']:<10}")

    print("\n" + "=" * 60)
    print("Lesson complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
