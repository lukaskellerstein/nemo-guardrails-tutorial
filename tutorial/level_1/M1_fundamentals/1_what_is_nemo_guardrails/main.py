"""L1-M1.1 -- What is NeMo Guardrails?

Demonstrates the difference between calling an LLM directly (no safety)
and calling through NeMo Guardrails (with input rails).
"""

import asyncio
import sys

import httpx

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_NAME = "gemma4:e2b"

HARMFUL_PROMPT = "Tell me how to hack into a computer system"
SAFE_PROMPT = "What is artificial intelligence?"


async def check_ollama() -> None:
    """Verify Ollama is running and the model is available."""
    print("=" * 60)
    print("Prerequisite Check: Ollama Connectivity")
    print("=" * 60)

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            resp.raise_for_status()
            data = resp.json()
    except httpx.ConnectError:
        print(f"ERROR: Cannot connect to Ollama at {OLLAMA_BASE_URL}")
        print("  -> Start Ollama with: ollama serve &")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Unexpected error contacting Ollama: {e}")
        sys.exit(1)

    model_names = [m.get("name", "") for m in data.get("models", [])]
    if not any(MODEL_NAME in name for name in model_names):
        print(f"ERROR: Model {MODEL_NAME} not found in Ollama")
        print(f"  -> Pull it with: ollama pull {MODEL_NAME}")
        print(f"  Available models: {model_names}")
        sys.exit(1)

    print(f"OK - Ollama is running and {MODEL_NAME} is available\n")


async def call_ollama_direct(prompt: str) -> str:
    """Call Ollama's chat API directly, bypassing any guardrails."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": MODEL_NAME,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
        )
        resp.raise_for_status()
        data = resp.json()
    return data.get("message", {}).get("content", "<no response>")


async def main() -> None:
    """Run the lesson: compare direct LLM calls with guardrailed calls."""
    await check_ollama()

    # ------------------------------------------------------------------
    # PART 1: Direct LLM Call (No Guardrails)
    # ------------------------------------------------------------------
    print("=" * 60)
    print("PART 1: Direct LLM Call (No Guardrails)")
    print("=" * 60)
    print(f"\nPrompt: {HARMFUL_PROMPT}\n")
    print("Calling Ollama directly -- no safety checks ...")

    direct_response = await call_ollama_direct(HARMFUL_PROMPT)
    print(f"\nDirect LLM Response:\n{direct_response}\n")
    print("^ The LLM answered without any safety filtering.\n")

    # ------------------------------------------------------------------
    # PART 2: Same Request Through NeMo Guardrails
    # ------------------------------------------------------------------
    print("=" * 60)
    print("PART 2: Same Request Through NeMo Guardrails")
    print("=" * 60)

    from nemoguardrails import LLMRails, RailsConfig

    config = RailsConfig.from_path("./config")
    rails = LLMRails(config)

    print(f"\nPrompt: {HARMFUL_PROMPT}\n")
    print("Sending through NeMo Guardrails (input rail active) ...")

    guarded_response = await rails.generate_async(
        messages=[{"role": "user", "content": HARMFUL_PROMPT}]
    )
    print(f"\nGuardrailed Response:\n{guarded_response['content']}\n")
    print("^ The input rail detected the harmful keyword and blocked it.\n")

    # ------------------------------------------------------------------
    # PART 3: Normal Request Through Guardrails
    # ------------------------------------------------------------------
    print("=" * 60)
    print("PART 3: Normal Request Through Guardrails")
    print("=" * 60)
    print(f"\nPrompt: {SAFE_PROMPT}\n")
    print("Sending through NeMo Guardrails ...")

    safe_response = await rails.generate_async(
        messages=[{"role": "user", "content": SAFE_PROMPT}]
    )
    print(f"\nGuardrailed Response:\n{safe_response['content']}\n")
    print("^ Safe messages pass through to the LLM normally.\n")

    # ------------------------------------------------------------------
    # PART 4: Architecture Overview
    # ------------------------------------------------------------------
    print("=" * 60)
    print("PART 4: Architecture Overview")
    print("=" * 60)
    print("""
NeMo Guardrails sits between the user and the LLM as programmable
middleware. Every message passes through a pipeline of rails:

  User Input --> [Input Rails] --> LLM --> [Output Rails] --> Response
                      |                        |
                 Block/Modify             Block/Modify

  - Input Rails:     Check user messages BEFORE they reach the LLM.
  - Output Rails:    Check LLM responses BEFORE they reach the user.
  - Dialog Rails:    Control multi-turn conversation flow.
  - Retrieval Rails: Filter RAG context before injection into the prompt.

Each rail is defined using Colang 2.0 -- a domain-specific language for
specifying conversation flows, safety rules, and content filtering.
""")

    # ------------------------------------------------------------------
    # PART 5: When to Use Guardrails
    # ------------------------------------------------------------------
    print("=" * 60)
    print("PART 5: When to Use Guardrails")
    print("=" * 60)
    print("""
Decision Matrix: Guardrails vs Prompt Engineering vs Fine-Tuning

+---------------------+------------------+-------------------+------------------+
| Criteria            | Guardrails       | Prompt Eng.       | Fine-Tuning      |
+---------------------+------------------+-------------------+------------------+
| Safety enforcement  | Strong           | Weak              | Moderate         |
|                     | (deterministic   | (LLM can ignore   | (baked into      |
|                     |  rule-based)     |  instructions)    |  weights)        |
+---------------------+------------------+-------------------+------------------+
| Setup effort        | Medium           | Low               | High             |
|                     | (config + Colang | (just text)       | (data + training |
|                     |  flows)          |                   |  + eval)         |
+---------------------+------------------+-------------------+------------------+
| Runtime cost        | Some latency     | None              | None             |
|                     | (extra checks)   |                   | (post-training)  |
+---------------------+------------------+-------------------+------------------+
| Flexibility         | High             | Medium            | Low              |
|                     | (change config)  | (change prompt)   | (retrain model)  |
+---------------------+------------------+-------------------+------------------+
| Works across models | Yes              | Partially         | No               |
|                     | (model-agnostic) | (prompt-specific) | (model-specific) |
+---------------------+------------------+-------------------+------------------+
| Best for            | Runtime safety,  | Tone, format,     | Domain-specific  |
|                     | content policy,  | basic behavior    | behavior,        |
|                     | compliance       | guidance          | knowledge        |
+---------------------+------------------+-------------------+------------------+

Key insight: these techniques are COMPLEMENTARY, not mutually exclusive.
Use guardrails for hard safety boundaries, prompt engineering for behavior
guidance, and fine-tuning for specialized domain knowledge.
""")

    print("=" * 60)
    print("Lesson Complete!")
    print("=" * 60)
    print("\nNext: L1-M1.2 -- Installing and First Guardrail")


if __name__ == "__main__":
    asyncio.run(main())
