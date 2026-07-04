"""NeMo Guardrails Tutorial - Infrastructure Verification Script.

Checks that Ollama and NeMo Guardrails are properly configured.
"""

import asyncio

import httpx

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_NAME = "gemma4:e2b"


async def check_ollama_running() -> bool:
    """Check that Ollama is running and reachable."""
    print("\n[1/3] Checking Ollama is running ...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            resp.raise_for_status()
        print(f"PASS - Ollama is running at {OLLAMA_BASE_URL}")
        return True
    except httpx.ConnectError:
        print(f"FAIL - Cannot connect to Ollama at {OLLAMA_BASE_URL}")
        print("  -> Run: ollama serve &")
        return False
    except Exception as e:
        print(f"FAIL - Unexpected error contacting Ollama: {e}")
        return False


async def check_model_available() -> bool:
    """Check that the required model is pulled in Ollama."""
    print("\n[2/3] Checking gemma4:e2b model is available ...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            resp.raise_for_status()
            data = resp.json()

        model_names = [m.get("name", "") for m in data.get("models", [])]
        if any(MODEL_NAME in name for name in model_names):
            print(f"PASS - Model {MODEL_NAME} is available")
            return True

        print(f"FAIL - Model {MODEL_NAME} not found in Ollama")
        print(f"  -> Run: ollama pull {MODEL_NAME}")
        print(f"  Available models: {model_names}")
        return False
    except Exception as e:
        print(f"FAIL - Could not list models: {e}")
        return False


async def check_nemo_guardrails() -> bool:
    """Test NeMo Guardrails end-to-end with Ollama."""
    print("\n[3/3] Testing NeMo Guardrails with Ollama ...")
    try:
        from nemoguardrails import LLMRails, RailsConfig

        yaml_content = f"""
models:
  - type: main
    engine: ollama
    model: {MODEL_NAME}
"""
        config = RailsConfig.from_content(
            colang_content="",
            yaml_content=yaml_content,
        )
        rails = LLMRails(config)

        response = await rails.generate_async(
            messages=[{"role": "user", "content": "Hello!"}]
        )
        content = response.get("content", "")
        print("PASS - NeMo Guardrails generated a response")
        print(f"Response: {content[:200]}")
        return True
    except ImportError:
        print("FAIL - nemoguardrails package not installed")
        print("  -> Run: uv sync")
        return False
    except Exception as e:
        print(f"FAIL - NeMo Guardrails error: {e}")
        return False


async def main() -> None:
    """Run all infrastructure checks."""
    print("=" * 60)
    print("NeMo Guardrails Tutorial - Infrastructure Verification")
    print("=" * 60)

    results = [
        await check_ollama_running(),
        await check_model_available(),
        await check_nemo_guardrails(),
    ]

    print()
    print("=" * 60)
    if all(results):
        print("All checks passed. You are ready to start the tutorial.")
    else:
        passed = sum(results)
        print(f"{passed}/{len(results)} checks passed. Fix the failures above.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
