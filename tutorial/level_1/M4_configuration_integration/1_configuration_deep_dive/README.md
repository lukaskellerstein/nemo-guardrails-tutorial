# L1-M4.1 -- Configuration Deep Dive

**Level:** Essentials
**Duration:** 30 min

## Overview

Master NeMo Guardrails configuration -- multi-model setups, prompt customization, and debugging tools. You will learn how `config.yml` is structured, how to separate generation and safety models for performance, how to write better safety prompts, and how to debug rail decisions.

## Prerequisites

- Completed: L1-M3.4 -- Dialog Rails
- Ollama running with `gemma4:e2b` model
- `uv` package manager installed

## Concepts

### config.yml Anatomy

Every NeMo Guardrails project centers on a `config.yml` file with four main sections:

| Section | Purpose |
|---------|---------|
| `models` | Which LLMs to use, their engines, and connection details |
| `instructions` | System-level persona and behavioral guidelines |
| `rails` | Which input, output, dialog, and retrieval rails to activate |
| `sample_conversation` | Example interactions to teach the LLM the expected style (optional) |

### Multi-Model Configuration

By default, a single model handles both conversation and safety checks. In production, this is wasteful -- safety checks are simple classification tasks that do not need a large model.

NeMo Guardrails supports declaring multiple model entries with different `type` values:

- **`type: main`** -- the primary conversational model (used for generation)
- **`type: self_check`** -- dedicated model for self-check input/output rails

By pointing `self_check` at a smaller, faster model, you reduce per-request latency without sacrificing generation quality.

### Prompt Templates

Safety checks are driven by prompt templates in `prompts.yml`. These use Jinja2-style template variables:

- `{{ user_input }}` -- substituted with the user's message (for input rails)
- `{{ bot_response }}` -- substituted with the bot's reply (for output rails)

The quality of these prompts directly affects safety check accuracy. A vague prompt leads to inconsistent classification; a detailed prompt with numbered rules, an assigned role, and explicit ambiguity handling produces more reliable results.

### Logging and Debugging

When a message is unexpectedly blocked or allowed, you need to understand why. NeMo Guardrails provides:

- **`log_llm_calls: true`** in `config.yml` -- logs all LLM calls including safety check prompts/responses
- **Python logging** -- `logging.getLogger("nemoguardrails").setLevel(logging.DEBUG)`
- **Explain mode** -- `rails.explain()` returns the full execution trace after a call

## Step-by-Step

### Step 1: Configuration Structure Overview

The lesson begins by laying out the anatomy of a NeMo Guardrails config directory: `config.yml` for model and rail settings, `prompts.yml` for safety prompt templates, and `rails/` for Colang flow definitions.

### Step 2: Single-Model Configuration

Load `config_single/`, which uses one model (`gemma4:e2b`) for both conversation and safety checks. Send a test message and observe the response.

```yaml
# config_single/config.yml
models:
  - type: main
    engine: ollama
    model: gemma4:e2b

rails:
  input:
    flows:
      - self check input
  config:
    log_llm_calls: true
```

This is the simplest setup -- good for local development and testing.

### Step 3: Multi-Model Configuration

Load `config_multi/`, which declares two model entries: `main` for conversation and `self_check` for safety classification. Both point to `gemma4:e2b` here, but in production the `self_check` entry would point to a smaller, faster model.

```yaml
# config_multi/config.yml
models:
  - type: main
    engine: ollama
    model: gemma4:e2b

  - type: self_check
    engine: ollama
    model: gemma4:e2b    # Would be a smaller model in production
```

Both input and output rails are enabled, each driven by detailed prompt templates.

### Step 4: Prompt Template Customization

Compare the basic prompt in `config_single/prompts.yml` with the detailed prompt in `config_multi/prompts.yml`. The detailed version:

- Assigns a role ("safety classifier")
- Numbers the policy rules
- Provides explicit evaluation instructions
- Handles ambiguity ("err on the side of caution")

Better prompts produce more consistent and accurate safety classifications.

### Step 5: Logging and Debugging

Learn three tools for debugging rail decisions:

1. `log_llm_calls: true` in the rails config section
2. Python `logging` module targeting `nemoguardrails`
3. `rails.explain()` for the full execution trace

A sample trace shows exactly which rail caught a message, the prompt sent to the LLM, and the LLM's classification decision.

### Step 6: Configuration Best Practices

Review a table of best practices: use fast safety models, enable logging in development, customize prompts for your domain, number policy rules, and adopt rails incrementally.

## Running the Lesson

```bash
cd tutorial/level_1/M4_configuration_integration/1_configuration_deep_dive
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
  L1-M4.1 -- Configuration Deep Dive
============================================================

Checking Ollama connectivity...
[OK] Ollama is running. gemma4 model found.

============================================================
  Configuration Structure Overview
============================================================

  Every NeMo Guardrails project lives in a config directory...
  The config.yml file has four main sections:
  1. MODELS ...
  2. INSTRUCTIONS ...
  3. RAILS ...
  4. SAMPLE CONVERSATION ...

============================================================
  Config A: Single Model
============================================================

  Loading config from: .../config_single

  [OK] Single-model config loaded successfully.

  This configuration uses ONE model (gemma4:e2b) for
  both conversation and safety checks.

  User: What is machine learning?
  Bot:  Machine learning is a subset of artificial intelligence
        that enables systems to learn from data...

============================================================
  Config B: Multi-Model Setup
============================================================

  Loading config from: .../config_multi

  [OK] Multi-model config loaded successfully.

  This configuration declares TWO model entries:
    - type: main          # For conversation
    - type: self_check    # For safety checks

  User: What is machine learning?
  Bot:  Machine learning is a branch of AI focused on building
        systems that learn from data...

============================================================
  Prompt Template Customization
============================================================

  Safety checks are driven by prompt templates...
  BASIC PROMPT vs DETAILED PROMPT comparison...
  KEY DIFFERENCES: role assignment, numbered rules,
  explicit instructions, ambiguity handling...

============================================================
  Logging and Debugging
============================================================

  1. LOG_LLM_CALLS in config.yml
  2. PYTHON LOGGING
  3. EXPLAIN MODE (rails.explain())

  SAMPLE DEBUG OUTPUT showing rail execution trace...

============================================================
  Configuration Best Practices
============================================================

  Practice                                 Why
  ---------------------------------------- ------------------------------
  Use a fast model for safety checks       Reduces latency per request
  Enable log_llm_calls in development      Debug blocked/allowed decisions
  Customize prompts for your domain        Generic prompts miss edge cases
  ...

============================================================
  Summary
============================================================

  In this lesson you explored:
  1. config.yml anatomy
  2. Single-model config (dev)
  3. Multi-model config (production)
  4. Prompt templates
  5. Logging and debugging
  6. Best practices

  Next: L1-M4.2 -- Python API Integration
```

Note: Actual LLM responses will vary. The structure and section flow will be consistent.

## Key Takeaways

- **config.yml** has four sections: `models`, `instructions`, `rails`, and optionally `sample_conversation` -- understanding this structure is essential for any NeMo Guardrails project.
- **Multi-model config** lets you use a fast, small model for safety checks (type: `self_check`) while keeping a larger model for conversation (type: `main`) -- this reduces latency significantly in production.
- **Prompt templates** in `prompts.yml` drive safety decisions. Detailed prompts with numbered rules, role assignment, and explicit instructions produce more reliable classification than vague, generic prompts.
- **Logging and debugging** tools (`log_llm_calls`, Python logging, `rails.explain()`) are essential for understanding why messages are blocked or allowed.
- **Start simple** with a single-model config for development, then graduate to multi-model configuration for production deployment.

## Next Steps

In **L1-M4.2 -- Python API Integration**, you will learn to use NeMo Guardrails programmatically: the `RailsConfig` and `LLMRails` Python API, integration with FastAPI for serving guardrailed endpoints, and streaming responses with active safety checks.
