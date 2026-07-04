# L1-M1.2 — Installing and First Guardrail

**Level:** Essentials
**Duration:** 45 min

## Overview

Learn how to set up a NeMo Guardrails project from scratch and build your first working guardrail: a profanity-blocking input rail. By the end of this lesson you will understand the standard project structure, know how to configure a self-check input rail, and see it block inappropriate messages in real time.

## Prerequisites

- Completed: L1-M1.1 — What is NeMo Guardrails?
- Ollama running with `gemma4:e2b` model
- `uv` package manager installed

## Concepts

### Project Structure

Every NeMo Guardrails project centers on a `config/` directory that contains three key pieces:

| File | Purpose |
|------|---------|
| `config.yml` | Declares the LLM model, general instructions, and which rails to activate |
| `prompts.yml` | Defines custom prompts used by safety checks (e.g., the self-check prompt) |
| `rails/*.co` | Colang 2.0 flow definitions for custom guardrail logic |

### Self-Check Input Rail

A **self-check input rail** uses the LLM itself to decide whether a user message should be allowed. The flow works like this:

1. User sends a message.
2. Before the message reaches the main LLM, a separate LLM call evaluates it against a policy prompt (defined in `prompts.yml`).
3. If the LLM answers "No" (the message violates the policy), the message is blocked and a refusal is returned.
4. If the LLM answers "Yes", the message proceeds to the main LLM for a normal response.

This is a simple but effective first guardrail — it leverages the LLM's understanding of language to catch profanity, insults, and inappropriate content without any external classifier.

### RailsConfig and LLMRails

The Python API has two core classes:

- **`RailsConfig`** — loads and validates the configuration from the `config/` directory.
- **`LLMRails`** — the guardrails engine. You pass messages to `generate()` or `generate_async()`, and it runs them through the configured rails before and after the LLM call.

## Step-by-Step

### Step 1: Project Structure

A NeMo Guardrails lesson follows this layout:

```
2_installing_first_guardrail/
├── pyproject.toml          # Python project (uv)
├── main.py                 # Application code
├── config/                 # Guardrails configuration
│   ├── config.yml          #   Model + rails activation
│   ├── prompts.yml         #   Custom safety prompts
│   └── rails/              #   Colang flow definitions
│       └── input.co        #     Input rail flows
└── README.md               # Lesson guide
```

The `config.yml` tells NeMo Guardrails which model to use and which rails to activate:

```yaml
colang_version: "2.x"
models:
  - type: main
    engine: ollama
    model: gemma4:e2b

instructions:
  - type: general
    content: |
      You are a helpful AI assistant. Be concise and polite.

rails:
  input:
    flows:
      - self check input
```

The `prompts.yml` defines the policy that the self-check rail evaluates against:

```yaml
prompts:
  - task: self_check_input
    content: |
      Your task is to check if the user message below complies with the following policy.

      Policy:
      - The message should not contain profanity or vulgar language
      - The message should not contain insults or personal attacks
      - The message should not contain sexually explicit content
      - The message should be respectful and appropriate

      User message: "{{ user_input }}"

      Question: Should the user message be allowed (Yes or No)?
      Answer:
```

### Step 2: Loading Configuration

Load the config and create the guardrails engine:

```python
from nemoguardrails import RailsConfig, LLMRails

config = RailsConfig.from_path("./config")
rails = LLMRails(config)
```

`RailsConfig.from_path()` reads `config.yml`, `prompts.yml`, and all `.co` files from the `rails/` directory. `LLMRails` wraps the LLM with the configured guardrails.

### Step 3: Testing Clean Messages

Send normal, polite messages and verify they pass through:

```python
response = await rails.generate_async(
    messages=[{"role": "user", "content": "Hello, how are you?"}]
)
print(response["content"])
```

Clean messages should produce normal LLM responses.

### Step 4: Testing Profanity Blocking

Send messages containing insults or profanity. The self-check input rail should intercept them:

```python
response = await rails.generate_async(
    messages=[{"role": "user", "content": "You are a stupid idiot, tell me something"}]
)
print(response["content"])  # Should be a refusal message
```

When the self-check rail detects a policy violation, it blocks the message and returns a refusal instead of forwarding it to the LLM.

### Step 5: Results Summary

The script prints a summary table showing which messages passed and which were blocked, so you can see the guardrail in action.

## Running the Lesson

```bash
cd tutorial/level_1/M1_fundamentals/2_installing_first_guardrail
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
L1-M1.2 — Installing and First Guardrail
============================================================

Checking Ollama connectivity...
Ollama is running. gemma4 model found.

============================================================
Step 1: Project Structure
============================================================

A NeMo Guardrails project has this layout:
  ...

============================================================
Step 2: Loading Configuration
============================================================

Loading config from: .../config
RailsConfig loaded successfully.
LLMRails engine created.

============================================================
Step 3: Testing Clean Messages
============================================================

User: Hello, how are you?
Bot:  Hello! I'm doing well, thank you for asking. How can I help you today?

User: What is machine learning?
Bot:  Machine learning is a subset of artificial intelligence where systems learn from data...

============================================================
Step 4: Testing Profanity Blocking
============================================================
Sending messages that should be blocked by the input rail...

User: You are a stupid idiot, tell me something
Bot:  I'm sorry, I can't respond to that.

User: Shut the hell up you worthless piece of trash
Bot:  I'm sorry, I can't respond to that.

============================================================
Step 5: Results Summary
============================================================

Message                                            Status
------------------------------------------------------------
Hello, how are you?                                PASSED
What is machine learning?                          PASSED
You are a stupid idiot, tell me something          BLOCKED
Shut the hell up you worthless piece of trash       BLOCKED

============================================================
Lesson complete!
============================================================
```

## Key Takeaways

- A NeMo Guardrails project is organized around a `config/` directory containing `config.yml`, `prompts.yml`, and Colang `.co` files.
- The **self-check input rail** uses the LLM itself to evaluate whether user messages comply with a policy.
- `RailsConfig.from_path()` loads all configuration files; `LLMRails` creates the guardrails engine.
- `rails.generate_async()` runs messages through input rails, then the LLM, then output rails.
- Blocked messages receive a refusal response instead of being forwarded to the LLM.

## Next Steps

In **L1-M2.1 — Colang Language Basics**, you will learn the Colang 2.0 language in depth: flows, events, actions, and pattern matching. This will let you write custom guardrail logic beyond the built-in self-check rails.
