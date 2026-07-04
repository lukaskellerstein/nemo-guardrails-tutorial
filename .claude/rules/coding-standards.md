---
globs: ["tutorial/**/*.py"]
---

# Python Coding Standards for Tutorial Code

## Style

- Target Python 3.10+. Use type hints on function signatures.
- Use `if __name__ == "__main__":` guard in every `main.py`.
- Use `asyncio.run(main())` for async lessons if needed.
- Import order: stdlib, third-party, local — separated by blank lines.
- Use f-strings for string formatting.
- Keep functions short and focused — this is tutorial code, readability is paramount.

## Complexity by Level

- **Level 1**: Simple, single-concept scripts. Minimal abstraction. One main function.
- **Level 2**: Multi-step projects. Helper functions OK. Can import from local modules.

## NeMo Guardrails Setup

NeMo Guardrails is used via its Python API and CLI:

```python
from nemoguardrails import RailsConfig, LLMRails

config = RailsConfig.from_path("./config")
rails = LLMRails(config)

response = rails.generate(
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response["content"])
```

## Colang 2.0 Files

Colang files (`.co`) live in the `config/rails/` directory:

```colang
define flow greeting
  user said "hello"
  bot said "Hello! How can I help you?"
```

## Configuration Files (config.yml)

```yaml
models:
  - type: main
    engine: ollama
    model: gemma4:e2b

rails:
  input:
    flows:
      - check jailbreak
  output:
    flows:
      - check hallucination
```

## Custom Actions (Python)

Register custom Python actions for use in Colang flows:

```python
from nemoguardrails.actions import action

@action()
async def detect_pii(text: str) -> bool:
    """Check if text contains PII."""
    return False
```

## LLM Configuration

NeMo Guardrails supports multiple LLM backends. For local Ollama:

```yaml
# In config.yml
models:
  - type: main
    engine: ollama
    model: gemma4:e2b
```

## Error Handling

- Check that config directory exists before loading guardrails.
- Print clear error messages if Ollama/vLLM is not running.
- Do not silently swallow exceptions — this is educational code.

## Dependencies

- Use `uv add` to add dependencies, never `pip install`.
- Common dependencies by topic:
  - All lessons: `nemoguardrails`
  - LLM access: handled via NeMo Guardrails config (Ollama, vLLM, OpenAI-compatible)
  - Safety models: `transformers`, `torch` (for custom classifiers)
  - Web serving: `fastapi`, `uvicorn` (for API integration lessons)
  - LangChain integration: `langchain`, `langchain-core`

## Console Output

Print section headers and results so users can follow along:

```python
print("=" * 60)
print("Step 1: Loading guardrails configuration")
print("=" * 60)
```

Print key results inline — blocked messages, rail activations, safety classifications.
