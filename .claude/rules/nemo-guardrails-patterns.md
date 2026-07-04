# NeMo Guardrails Patterns and APIs

## Core Concepts by Level

### Level 1 — Essentials

#### Fundamentals (L1-M1)
- NeMo Guardrails = programmable middleware between user and LLM
- Guardrail types: input rails, output rails, dialog rails, retrieval rails
- Architecture: user → input rails → LLM → output rails → user
- Colang 2.0: DSL for defining guardrail logic
- Project structure: `config.yml` + `rails/*.co` + optional `prompts.yml`
- CLI: `nemoguardrails chat`, `nemoguardrails server`
- Python API: `RailsConfig`, `LLMRails`

#### Colang 2.0 (L1-M2)
- Event-driven language for conversation control
- Core concepts: flows, events, actions, variables
- Flow syntax: `define flow`, `user said`, `bot said`
- Pattern matching: regex, intent-based, keyword-based
- Advanced: conditionals (`if`/`else`/`when`), loops, sub-flows
- Combinators: `any`, `all` for parallel event matching
- Custom actions: calling Python functions from Colang

#### Input and Output Rails (L1-M3)
- Input rails: content moderation, jailbreak detection, topic control, PII detection
- Output rails: hallucination detection, sensitive topic filtering, content policy
- Retrieval rails: filtering RAG context before injection
- Dialog rails: multi-turn conversation control, canonical forms, topic steering
- Self-check: using the LLM to evaluate its own output
- Fallback responses for blocked content

#### Configuration and Integration (L1-M4)
- `config.yml`: model config, rails activation, prompts
- Multiple model support: main model + safety model
- Python API: `RailsConfig.from_path()`, `LLMRails`, `rails.generate()`
- Integration with FastAPI, LangChain (`NeMoGuardrailsRunnable`)
- Streaming with guardrails

### Level 2 — Practitioner

#### Advanced Safety Patterns (L2-M1)
- Defense in depth: combining multiple safety layers
- Complementary techniques: statistical classifiers, LLM judges, rule-based filters
- Custom safety classifiers: training, integrating as Colang actions
- Hugging Face safety models, Llama Guard integration
- Guardrails for AI agents: intercepting tool calls, validating parameters, MCP integration
- Multi-agent safety: different guardrail configs per agent role
- Red teaming guardrails: systematic adversarial testing, attack categories
- Automated red teaming with Garak
- Measuring safety: bypass rates, false positive rates

#### Production and OpenShift AI (L2-M2)
- Containerized NeMo Guardrails deployment
- Guardrails Orchestrator on OpenShift AI
- Integration with TrustyAI detectors
- Monitoring and metrics: Prometheus metrics for guardrail activations
- Grafana dashboards, alerting on blocked request spikes
- Structured logging of rail activations

## Configuration Pattern (config.yml)

```yaml
models:
  - type: main
    engine: ollama
    model: gemma4:e2b

  # Optional: faster model for safety checks
  - type: safety
    engine: ollama
    model: gemma4:e2b

rails:
  input:
    flows:
      - check jailbreak
      - check toxicity
      - check topic
  output:
    flows:
      - check hallucination
      - check sensitive topics
```

## Colang 2.0 Patterns

### Basic Flow
```colang
define flow greeting
  user said "hello"
  bot said "Hello! How can I help you?"
```

### Input Rail Flow
```colang
define flow check jailbreak
  user said $message
  $is_jailbreak = execute check_jailbreak(message=$message)
  if $is_jailbreak
    bot refuse to respond
    stop
```

### Output Rail Flow
```colang
define flow check hallucination
  bot said $response
  $is_hallucination = execute check_hallucination(response=$response)
  if $is_hallucination
    bot said "I'm not confident in that answer. Let me try again."
    stop
```

### Custom Action (Python)
```colang
define flow check pii
  user said $message
  $has_pii = execute detect_pii(text=$message)
  if $has_pii
    bot said "I detected personal information. Please remove it."
    stop
```

## Python API Pattern

```python
from nemoguardrails import RailsConfig, LLMRails

config = RailsConfig.from_path("./config")
rails = LLMRails(config)

response = rails.generate(
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response["content"])
```

## Async Python API

```python
from nemoguardrails import RailsConfig, LLMRails

config = RailsConfig.from_path("./config")
rails = LLMRails(config)

response = await rails.generate_async(
    messages=[{"role": "user", "content": "Hello!"}]
)
```

## Custom Action Registration

```python
from nemoguardrails.actions import action

@action()
async def detect_pii(text: str) -> bool:
    """Check if text contains PII."""
    # Implementation here
    return False

# Register with rails
rails.register_action(detect_pii)
```

## Always Check the NeMo Guardrails Documentation
When implementing NeMo Guardrails features, verify the API exists and its signature by consulting:
- Documentation: https://docs.nvidia.com/nemo/guardrails/
- GitHub: https://github.com/NVIDIA/NeMo-Guardrails
- Colang 2.0 Guide: https://docs.nvidia.com/nemo/guardrails/colang_2/

Do NOT guess at API names, Colang syntax, or config options. Read the docs or source code if unsure.
