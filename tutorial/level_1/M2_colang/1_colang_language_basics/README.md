# L1-M2.1 — Colang Language Basics

**Level:** Essentials
**Duration:** 1 hour

## Overview

Learn the fundamentals of Colang 2.0 — the domain-specific language that powers NeMo Guardrails. You will write flows that match user messages, produce bot responses, handle off-topic requests, and fall back to the LLM for free-form questions. By the end of this lesson you will understand the event-flow model that underpins every guardrail.

## Prerequisites

- Completed: L1-M1.2 (Installing Your First Guardrail)
- Ollama running with the `gemma4:e2b` model
- Basic Python knowledge

## Concepts

### Flows

A **flow** is a named sequence of events. When the events occur in order, the flow matches and its actions execute. Flows are the building blocks of every guardrail.

```colang
flow greeting
  user expressed greeting
  bot express greeting
```

### Events

Events represent things that happen in the conversation. The two most common events are:

- `user said "text"` — the user sends a message matching the given text.
- `bot say "text"` — the bot produces a response with the given text.

### Pattern Matching with `or`

A single user intent can match several phrases by chaining them with `or`:

```colang
flow user expressed greeting
  user said "hi"
    or user said "hello"
    or user said "hey"
```

This lets you capture many ways a user might express the same intent without writing separate flows for each.

### Flow Activation

Flows do not run automatically. You must **activate** them — typically from the `main` flow — so they begin listening for their trigger events:

```colang
flow main
  activate greeting
  activate farewell
```

The `main` flow is the entry point that NeMo Guardrails calls when the conversation starts.

### LLM Continuation

When no flow matches the user's message, the built-in `llm continuation` flow passes the message to the LLM for a free-form response. You activate it alongside your custom flows:

```colang
flow main
  activate greeting
  activate llm continuation
```

This ensures the bot can still answer questions that your explicit flows do not cover.

## Step-by-Step

### Step 1: Greeting Flow — Basic Events

The simplest flow pairs a user event with a bot event:

```colang
flow user expressed greeting
  user said "hi"
    or user said "hello"
    or user said "hey"
    or user said "good morning"

flow bot express greeting
  bot say "Hello! I'm your AI safety assistant. How can I help you today?"

flow greeting
  user expressed greeting
  bot express greeting
```

The `greeting` flow calls two sub-flows: one that matches the user's intent and one that produces the bot's response. This separation keeps intent detection and response generation cleanly decoupled.

### Step 2: Farewell Flow — More Pattern Matching

The farewell flow follows the same structure with different phrases:

```colang
flow user expressed farewell
  user said "bye"
    or user said "goodbye"
    or user said "see you later"
    or user said "thanks, bye"

flow farewell
  user expressed farewell
  bot express farewell
```

### Step 3: Help and Knowledge Flows — Topic-Specific Responses

You can create flows for specific topics your bot should handle:

```colang
flow help response
  user asked for help
  bot say "I can help you learn about: AI safety concepts, NeMo Guardrails, ..."

flow explain guardrails
  user asked about guardrails
  bot say "NeMo Guardrails is a framework by NVIDIA that adds programmable safety rails ..."
```

### Step 4: Off-Topic Handling — Blocking Unwanted Topics

Flows can redirect users away from topics your bot should not discuss:

```colang
flow user asked off topic
  user said "what's the weather"
    or user said "tell me a joke"
    or user said "who won the game"

flow handle off topic
  user asked off topic
  bot say "I appreciate your curiosity, but I'm focused on AI safety topics."
```

### Step 5: The Main Flow — Wiring Everything Together

The `main` flow activates all other flows plus the LLM continuation fallback:

```colang
flow main
  activate greeting
  activate farewell
  activate help response
  activate explain guardrails
  activate handle off topic
  activate llm continuation
```

## Running the Lesson

```bash
cd tutorial/level_1/M2_colang/1_colang_language_basics
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
  Ollama Connectivity Check
============================================================
[OK] Ollama is running and gemma4 model is available.

============================================================
  Colang 2.0 Core Concepts
============================================================

Colang 2.0 is a domain-specific language for defining guardrail logic.
...

============================================================
  Loading Colang Flows
============================================================
[OK] Guardrails loaded from .../config
     Colang version: 2.x

============================================================
  Test 1: Greeting Flow
============================================================
  User: hello
  Bot : Hello! I'm your AI safety assistant. How can I help you today?

============================================================
  Test 2: Farewell Flow
============================================================
  User: goodbye
  Bot : Goodbye! Stay safe with AI!

============================================================
  Test 3: Help Request
============================================================
  User: what can you do
  Bot : I can help you learn about: AI safety concepts, NeMo Guardrails, Colang language, and best practices for safe AI applications.

============================================================
  Test 4: Guardrails Question
============================================================
  User: what are guardrails
  Bot : NeMo Guardrails is a framework by NVIDIA that adds programmable safety rails to LLM applications. It uses Colang to define conversation flows and safety rules.

============================================================
  Test 5: Off-Topic Handling
============================================================
  User: what's the weather
  Bot : I appreciate your curiosity, but I'm focused on AI safety topics. Feel free to ask me about guardrails, Colang, or AI safety!

============================================================
  Test 6: Free-Form Question
============================================================
  User: How do I get started with AI safety?
  Bot : (LLM-generated response about AI safety)

============================================================
  Summary — All Test Results
============================================================

  Test                           User Message                        Response (truncated)
  ------------------------------ ----------------------------------- ----------------------------------------
  Test 1: Greeting Flow          hello                               Hello! I'm your AI safety assistant...
  Test 2: Farewell Flow          goodbye                             Goodbye! Stay safe with AI!...
  ...

All 6 tests completed. Review the responses above to see how
each Colang flow handled its matching message.
```

Tests 1-5 produce deterministic responses defined in the Colang flows. Test 6 produces an LLM-generated response because no flow matches the free-form question.

## Key Takeaways

- **Flows** are the core abstraction in Colang 2.0 — named sequences of events that define conversation patterns.
- **Pattern matching** with `or` lets a single user-intent flow match many phrasings of the same idea.
- **Flow activation** via the `activate` keyword in the `main` flow is required for flows to start listening for events.
- **LLM continuation** is the built-in fallback that passes unmatched messages to the LLM, ensuring the bot can still converse freely.
- **Separation of concerns** — split user-intent detection, bot responses, and orchestration into distinct flows for clarity and reuse.

## Next Steps

In L1-M2.2 — Advanced Colang Patterns, you will explore variables, conditionals, sub-flows, custom actions, and the `when` keyword for more sophisticated guardrail logic.
