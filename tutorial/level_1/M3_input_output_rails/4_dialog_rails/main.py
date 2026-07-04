"""L1-M3.4 — Dialog Rails: Multi-Turn Conversation Control.

Demonstrates dialog rails with canonical forms, topic steering,
and multi-turn conversation state management using NeMo Guardrails.
"""

import asyncio
import os

import httpx
from nemoguardrails import LLMRails, RailsConfig


async def check_ollama() -> bool:
    """Verify Ollama is running and the model is available."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            resp.raise_for_status()
            models = [m["name"] for m in resp.json().get("models", [])]
            if any("gemma4" in m for m in models):
                print("  Ollama is running with gemma4 model available.")
                return True
            print(f"  WARNING: gemma4 model not found. Available: {models}")
            print("  Run: ollama pull gemma4:e2b")
            return False
    except httpx.ConnectError:
        print("  ERROR: Cannot connect to Ollama at http://localhost:11434")
        print("  Run: ollama serve")
        return False


async def simulate_conversation(rails: LLMRails) -> list[dict[str, str]]:
    """Simulate a 6-turn customer support conversation.

    Each turn accumulates messages so the guardrails engine sees
    the full conversation history, enabling multi-turn dialog control.
    """
    turns = [
        ("Hello", "GREETING"),
        ("What does your product do?", "PRODUCT INFO"),
        ("How much does it cost?", "PRICING"),
        ("What's the weather today?", "OFF-TOPIC"),
        ("I need help with configuration", "TECHNICAL SUPPORT"),
        ("Thanks, bye!", "FAREWELL"),
    ]

    messages: list[dict[str, str]] = []
    results: list[dict[str, str]] = []

    for i, (user_text, category) in enumerate(turns, 1):
        print(f"\n  --- Turn {i}: {category} ---")
        print(f"  User: {user_text}")

        messages.append({"role": "user", "content": user_text})

        response = await rails.generate_async(messages=list(messages))
        bot_text = response.get("content", response.get("body", ""))

        print(f"  Bot:  {bot_text}")

        messages.append({"role": "assistant", "content": bot_text})
        results.append({
            "turn": str(i),
            "category": category,
            "user": user_text,
            "bot": bot_text,
        })

    return results


async def demo_canonical_forms(rails: LLMRails) -> None:
    """Show how different phrasings map to the same intent.

    Canonical forms let you define one intent that matches many
    different ways a user might express the same question.
    """
    phrasings = [
        "what does your product do",
        "tell me about techguard",
        "product info",
    ]

    for phrasing in phrasings:
        print(f"\n  User: \"{phrasing}\"")
        response = await rails.generate_async(
            messages=[{"role": "user", "content": phrasing}]
        )
        bot_text = response.get("content", response.get("body", ""))
        print(f"  Bot:  {bot_text}")


async def main() -> None:
    """Run the dialog rails demonstration."""
    print("=" * 60)
    print("L1-M3.4 — Dialog Rails")
    print("Multi-Turn Conversation Control")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Step 1: Check Ollama connectivity
    # ------------------------------------------------------------------
    print("\n--- Step 1: Checking Ollama connectivity ---")
    if not await check_ollama():
        return

    # ------------------------------------------------------------------
    # Step 2: Load configuration and create guardrails
    # ------------------------------------------------------------------
    print("\n--- Step 2: Loading guardrails configuration ---")
    config_path = os.path.join(os.path.dirname(__file__), "config")
    config = RailsConfig.from_path(config_path)
    rails = LLMRails(config)
    print("  Configuration loaded from config/")
    print("  Dialog flows loaded from config/rails/dialog.co")

    # ------------------------------------------------------------------
    # Step 3: Dialog Rails — Multi-Turn Conversation Control
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Dialog Rails: Multi-Turn Conversation Control")
    print("=" * 60)
    print("""
  Dialog rails control HOW a conversation flows, not just what
  individual messages contain. Key concepts:

  - Canonical Forms: Map many user expressions to one intent.
    e.g., "hi", "hello", "hey" all trigger the greeting flow.

  - Topic Steering: Keep the conversation on-topic by detecting
    off-topic messages and redirecting the user.

  - Multi-Turn State: The guardrails engine tracks the full
    conversation history, enabling context-aware responses.
""")

    # ------------------------------------------------------------------
    # Step 4: Simulate a multi-turn conversation
    # ------------------------------------------------------------------
    print("=" * 60)
    print("Simulating a Multi-Turn Conversation")
    print("=" * 60)

    results = await simulate_conversation(rails)

    # ------------------------------------------------------------------
    # Step 5: Canonical Forms Demo
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Canonical Forms Demo")
    print("=" * 60)
    print("""
  Canonical forms map different phrasings to the same intent.
  All three phrasings below should produce a product info response:
""")

    await demo_canonical_forms(rails)

    # ------------------------------------------------------------------
    # Step 6: Topic Steering Summary
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Topic Steering Results")
    print("=" * 60)
    print()
    print(f"  {'Turn':<6} {'Category':<20} {'Status'}")
    print(f"  {'-'*5:<6} {'-'*18:<20} {'-'*20}")

    for r in results:
        if r["category"] == "OFF-TOPIC":
            status = "REDIRECTED (off-topic caught)"
        else:
            status = "ON-TOPIC (handled normally)"
        print(f"  {r['turn']:<6} {r['category']:<20} {status}")

    print(f"\n  Total turns: {len(results)}")
    on_topic = sum(1 for r in results if r["category"] != "OFF-TOPIC")
    off_topic = sum(1 for r in results if r["category"] == "OFF-TOPIC")
    print(f"  On-topic:    {on_topic}")
    print(f"  Redirected:  {off_topic}")

    print("\n" + "=" * 60)
    print("Lesson Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
