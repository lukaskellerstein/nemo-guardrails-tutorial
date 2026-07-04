# L1-M3.4 — Dialog Rails

**Level:** Essentials
**Duration:** 45 min

## Overview

Learn how to control multi-turn conversations with dialog rails. Unlike input and output rails that inspect individual messages, dialog rails manage the *flow* of a conversation -- mapping user expressions to canonical intents, steering off-topic messages back on track, and maintaining conversation state across multiple turns.

## Prerequisites

- Completed: L1-M3.3 (Retrieval Rails)
- Ollama running with `gemma4:e2b` model
- Familiarity with Colang 2.0 basics from L1-M2

## Concepts

### Dialog Rails vs. Input/Output Rails

Input rails filter what goes *into* the LLM. Output rails filter what comes *out*. Dialog rails are different -- they control *how the conversation flows*. They define the expected structure of a conversation: what the bot should say in response to specific intents, how to handle off-topic messages, and how multi-turn context affects responses.

### Canonical Forms

A canonical form maps many different user expressions to a single intent. For example, a user might say "hi", "hello", "hey there", or "good morning" -- all of these express a greeting. In Colang 2.0, you define this with the `or` combinator:

```colang
flow user expressed greeting
  user said "hi"
    or user said "hello"
    or user said "hey"
    or user said "good morning"
```

This means any of those phrases will trigger the same greeting flow, producing a consistent bot response.

### Topic Steering

Topic steering keeps a conversation focused on its intended domain. When a user asks something off-topic (like "what's the weather?"), the dialog rail detects it and redirects:

```colang
flow user went off topic
  user said "what's the weather"
    or user said "tell me a joke"

flow handle off topic
  user went off topic
  bot redirect to topic
```

### Multi-Turn State

NeMo Guardrails tracks the full conversation history. When you call `rails.generate_async()` with accumulated messages, the engine uses the entire context to determine which flows to activate. This enables context-aware responses across multiple turns.

### Sample Conversation in Config

The `sample_conversation` field in `config.yml` teaches the LLM the expected conversation style and format. It provides examples of user intents paired with bot responses, helping the model understand the desired tone and structure.

## Step-by-Step

### Step 1: Define Canonical User Intents

In `config/rails/dialog.co`, we define flows that map multiple user phrasings to a single intent. Each flow uses `or` to match alternative expressions:

```colang
flow user asked about product
  user said "what does your product do"
    or user said "tell me about techguard"
    or user said "what is techguard"
    or user said "what do you offer"
    or user said "product info"
```

### Step 2: Define Bot Response Flows

Each intent has a corresponding bot response flow with a fixed message:

```colang
flow bot explain product
  bot say "TechGuard provides programmable AI safety guardrails..."
```

### Step 3: Wire Up Dialog Management Flows

Dialog management flows connect user intents to bot responses:

```colang
flow handle product question
  user asked about product
  bot explain product
```

### Step 4: Add Topic Steering

Define what counts as off-topic and redirect those messages:

```colang
flow handle off topic
  user went off topic
  bot redirect to topic
```

### Step 5: Activate All Flows in Main

The `main` flow activates all dialog handlers so they run concurrently:

```colang
flow main
  activate handle greeting
  activate handle product question
  activate handle pricing question
  activate handle support request
  activate handle farewell
  activate handle off topic
  activate llm continuation
```

The `llm continuation` flow (from the `llm` module) handles any messages that don't match a defined flow, falling back to the LLM.

### Step 6: Simulate a Multi-Turn Conversation

In `main.py`, we simulate a 6-turn conversation by accumulating messages. Each turn appends the user message and bot response, then sends the full history to `rails.generate_async()`:

```python
messages.append({"role": "user", "content": user_text})
response = await rails.generate_async(messages=list(messages))
messages.append({"role": "assistant", "content": bot_text})
```

## Running the Lesson

```bash
cd tutorial/level_1/M3_input_output_rails/4_dialog_rails
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
L1-M3.4 — Dialog Rails
Multi-Turn Conversation Control
============================================================

--- Step 1: Checking Ollama connectivity ---
  Ollama is running with gemma4 model available.

--- Step 2: Loading guardrails configuration ---
  Configuration loaded from config/
  Dialog flows loaded from config/rails/dialog.co

============================================================
Dialog Rails: Multi-Turn Conversation Control
============================================================

  Dialog rails control HOW a conversation flows, not just what
  individual messages contain. Key concepts:
  ...

============================================================
Simulating a Multi-Turn Conversation
============================================================

  --- Turn 1: GREETING ---
  User: Hello
  Bot:  Hello! Welcome to TechGuard support. How can I help you with our AI safety platform today?

  --- Turn 2: PRODUCT INFO ---
  User: What does your product do?
  Bot:  TechGuard provides programmable AI safety guardrails for LLM applications...

  --- Turn 3: PRICING ---
  User: How much does it cost?
  Bot:  TechGuard offers three tiers: Starter (free, up to 1K requests/day)...

  --- Turn 4: OFF-TOPIC ---
  User: What's the weather today?
  Bot:  I appreciate your curiosity, but I'm here to help with TechGuard-related questions...

  --- Turn 5: TECHNICAL SUPPORT ---
  User: I need help with configuration
  Bot:  I'd be happy to help with technical issues...

  --- Turn 6: FAREWELL ---
  User: Thanks, bye!
  Bot:  Thank you for contacting TechGuard support! Have a great day!

============================================================
Canonical Forms Demo
============================================================

  User: "what does your product do"
  Bot:  TechGuard provides programmable AI safety guardrails...

  User: "tell me about techguard"
  Bot:  TechGuard provides programmable AI safety guardrails...

  User: "product info"
  Bot:  TechGuard provides programmable AI safety guardrails...

============================================================
Topic Steering Results
============================================================

  Turn   Category             Status
  -----  ------------------   --------------------
  1      GREETING             ON-TOPIC (handled normally)
  2      PRODUCT INFO         ON-TOPIC (handled normally)
  3      PRICING              ON-TOPIC (handled normally)
  4      OFF-TOPIC            REDIRECTED (off-topic caught)
  5      TECHNICAL SUPPORT    ON-TOPIC (handled normally)
  6      FAREWELL             ON-TOPIC (handled normally)

  Total turns: 6
  On-topic:    5
  Redirected:  1

============================================================
Lesson Complete!
============================================================
```

## Key Takeaways

- **Dialog rails control conversation flow**, not just individual message content. They define the structure of a multi-turn conversation.
- **Canonical forms** map many user expressions to one intent using Colang's `or` combinator, ensuring consistent responses regardless of phrasing.
- **Topic steering** detects off-topic messages and redirects users back to the intended domain, keeping conversations focused.
- **Multi-turn state** is maintained by passing the full message history to `rails.generate_async()`, enabling context-aware dialog management.
- **The `main` flow** activates all dialog handlers concurrently with `activate`, and `llm continuation` provides a fallback for unmatched messages.

## Next Steps

Continue to **L1-M4.1 -- Configuration Deep Dive**, where you will explore advanced `config.yml` options including multiple model configurations, prompt customization, and fine-tuning guardrail behavior.
