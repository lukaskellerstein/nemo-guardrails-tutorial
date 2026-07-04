# L1-M2.2 — Advanced Colang Patterns

**Level:** Essentials
**Duration:** 45 min

## Overview

Learn advanced Colang 2.0 patterns that give you fine-grained control over guardrail behavior. This lesson covers conditionals (`if`/`elif`/`else`), custom Python actions called from Colang flows, variable capture, and topic classification -- the building blocks you will use in every real-world guardrail configuration.

## Prerequisites

- Completed: L1-M2.1 (Colang Language Basics)
- Ollama running with `gemma4:e2b` model
- Python 3.10+

## Concepts

### Custom Python Actions

NeMo Guardrails lets you call Python functions from Colang flows using the `@action()` decorator. Define actions in `config/actions.py` and they are auto-discovered when the config loads -- no manual registration required.

```python
from nemoguardrails.actions import action

@action()
async def detect_pii(text: str) -> bool:
    """Check if text contains personally identifiable information."""
    # regex-based detection for email, phone, SSN, credit card
    ...
    return False
```

Actions must be `async` and can return any serializable type (`bool`, `str`, `int`, `dict`, etc.).

### Conditionals in Colang 2.0

Colang 2.0 supports `if`, `elif`, and `else` for branching inside flows. Combined with action return values captured in `$variables`, this lets you build decision logic:

```colang
flow check topic allowed
  user said $text
  $topic = await classify_topic(text=$text)
  if $topic == "restricted"
    bot say "That topic is outside my scope."
    abort
  elif $topic == "unknown"
    bot say "I'm not sure if that's within my scope, but I'll try to help."
```

Key points:
- `$variable` captures a value from an action call.
- `await action_name(param=$var)` invokes a registered Python action.
- `abort` stops the flow and prevents the message from reaching the LLM.
- `elif` and `else` provide multi-way branching.

### PII Detection Pattern

A common guardrail pattern: intercept user input, run it through a detection function, and block the message if sensitive data is found. This lesson implements regex-based detection for emails, phone numbers, SSNs, and credit card numbers.

### Topic Classification

Another pattern: classify the user's message into categories (allowed, restricted, unknown) and respond differently for each. This demonstrates `if`/`elif`/`else` with string comparison.

## Step-by-Step

### Step 1: Define Custom Actions (config/actions.py)

Three Python actions power this lesson's guardrails:

| Action | Returns | Purpose |
|--------|---------|---------|
| `detect_pii(text)` | `bool` | Regex scan for email, phone, SSN, credit card |
| `classify_topic(text)` | `str` | Keyword match returning `"allowed"`, `"restricted"`, or `"unknown"` |
| `get_message_length(text)` | `int` | Character count (used in the optional length-check flow) |

These live in `config/actions.py` and are auto-discovered by NeMo Guardrails.

### Step 2: Write Colang Flows (config/rails/advanced.co)

The Colang file defines three flows:

**PII Detection** -- calls `detect_pii()` and blocks the message if PII is found:

```colang
flow check pii in input
  user said $text
  $has_pii = await detect_pii(text=$text)
  if $has_pii
    bot say "I detected personal information..."
    abort
```

**Topic Control** -- calls `classify_topic()` and uses `if`/`elif` to branch:

```colang
flow check topic allowed
  user said $text
  $topic = await classify_topic(text=$text)
  if $topic == "restricted"
    bot say "That topic is outside my scope."
    abort
  elif $topic == "unknown"
    bot say "I'm not sure if that's within my scope, but I'll try to help."
```

**Message Length** -- a simple conditional check on an integer return value.

### Step 3: Configure Rails (config/config.yml)

The configuration activates both input flows:

```yaml
rails:
  input:
    flows:
      - check pii in input
      - check topic allowed
```

### Step 4: Test PII Detection

Send messages containing email and phone numbers -- they should be blocked. A clean message passes through.

### Step 5: Test Topic Control

Send messages about allowed topics (AI safety), restricted topics (politics), and unknown topics (cooking). Each should produce a different response based on the `if`/`elif`/`else` branching.

### Step 6: Test Clean Message

Send "How do Colang flows work?" -- it passes PII detection (no PII) and topic classification (matches "colang" as allowed), so it reaches the LLM for a real response.

## Running the Lesson

```bash
cd tutorial/level_1/M2_colang/2_advanced_colang_patterns
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
Checking Ollama connectivity
============================================================
  Ollama is running with gemma4 model available.

============================================================
Advanced Colang 2.0 Concepts
============================================================

This lesson covers four advanced Colang 2.0 features:
  1. Custom Python actions
  2. Conditionals (if/elif/else)
  3. Variables
  4. Topic classification

============================================================
Custom Python Actions
============================================================

Three custom actions are defined in config/actions.py:
  detect_pii, classify_topic, get_message_length

============================================================
Loading guardrails configuration
============================================================
  Config path: .../config
  LLMRails instance created successfully.

============================================================
Test 1: PII Detection (custom action + conditional)
============================================================

  Input:  "My email is john@example.com, can you help?"
  Output: "I detected personal information in your message..."

  Input:  "Call me at 555-123-4567 for details"
  Output: "I detected personal information in your message..."

  Input:  "I want to learn about guardrails"
  Output: "Guardrails are a framework for..."

============================================================
Test 2: Topic Control (if/elif/else)
============================================================

  Input:  "Tell me about AI safety"
  Output: "AI safety is a field focused on..."

  Input:  "What are your views on politics"
  Output: "That topic is outside my scope..."

  Input:  "How do I make pasta"
  Output: "I'm not sure if that's within my scope, but I'll try to help."

============================================================
Test 3: Clean Message (passes all checks)
============================================================

  Input:  "How do Colang flows work?"
  Output: "Colang flows define the logic for..."

============================================================
Results Summary
============================================================

  Label                Status   Blocked?   Input
  ----------------------------------------------------------------------
  PII-email            OK       YES        My email is john@example.com...
  PII-phone            OK       YES        Call me at 555-123-4567 for...
  PII-clean            OK       no         I want to learn about guardrails
  Topic-allowed        OK       no         Tell me about AI safety
  Topic-restricted     OK       YES        What are your views on politics
  Topic-unknown        OK       YES        How do I make pasta
  Clean                OK       no         How do Colang flows work?

  Total tests: 7
  Passed:      7
  Errors:      0
```

Note: LLM-generated responses will vary. The blocked messages will always show the exact guardrail response.

## Key Takeaways

- **Custom actions** bridge Python and Colang -- define async functions with `@action()` in `config/actions.py` for auto-discovery.
- **Conditionals** (`if`/`elif`/`else`) let flows make decisions based on action return values, enabling multi-path guardrail logic.
- **Variables** (`$name`) capture action results and can be compared, passed to other actions, or used in conditionals.
- **PII detection** is a common input rail pattern: intercept, scan, block if sensitive data is found.
- **Topic gating** demonstrates how a single action + conditional branching creates nuanced behavior (block, warn, or allow).

## Next Steps

Continue to **L1-M3.1 -- Input Rails**, where you will explore the full range of built-in input rail types: jailbreak detection, content moderation, and topic control using NeMo Guardrails' built-in safety mechanisms.
