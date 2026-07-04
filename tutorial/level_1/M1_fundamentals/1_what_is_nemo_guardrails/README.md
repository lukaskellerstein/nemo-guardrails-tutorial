# L1-M1.1 -- What is NeMo Guardrails?

**Level:** Essentials
**Duration:** 30 min

## Overview

This lesson introduces NeMo Guardrails -- NVIDIA's framework for adding programmable safety rails to LLM applications. You will see the difference between calling an LLM directly (no safety checks) and calling it through NeMo Guardrails (with input rails that block harmful requests). By the end, you will understand the guardrails architecture, the four types of rails, and when to use guardrails versus other safety approaches.

## Prerequisites

- Ollama running with `gemma4:e2b` model
- Completed infrastructure setup (`infra/`)

## Concepts

### The Problem

Large language models can produce harmful, off-topic, or incorrect outputs. A user can ask an LLM to help with malicious tasks, trick it into ignoring its instructions (jailbreaking), or receive responses that contain sensitive information. Prompt engineering alone cannot reliably prevent these issues -- the LLM may still comply with harmful requests despite system prompt instructions.

### The Solution: NeMo Guardrails

NeMo Guardrails is **programmable middleware** that sits between the user and the LLM. It intercepts messages before they reach the LLM (input rails) and responses before they reach the user (output rails). Unlike prompt engineering, guardrails enforce safety rules deterministically -- a blocked message stays blocked regardless of how clever the prompt is.

### Four Types of Rails

1. **Input Rails** -- Check and filter user messages *before* they reach the LLM. Used for: content moderation, jailbreak detection, topic control, PII detection.
2. **Output Rails** -- Check and filter LLM responses *before* they reach the user. Used for: hallucination detection, sensitive topic filtering, content policy enforcement.
3. **Dialog Rails** -- Control multi-turn conversation flow. Used for: keeping conversations on-topic across multiple turns, canonical form matching.
4. **Retrieval Rails** -- Filter RAG context before injection into the prompt. Used for: removing sensitive information from retrieved documents, preventing context poisoning.

### Architecture

```
User Input --> [Input Rails] --> LLM --> [Output Rails] --> Response
                    |                        |
               Block/Modify            Block/Modify
```

### Colang 2.0

Guardrail logic is defined using **Colang 2.0**, a domain-specific language for specifying conversation flows, safety rules, and content filtering. Colang flows describe what events to match (e.g., "user said something containing 'hack'") and what actions to take (e.g., block the message and respond with a refusal).

### Guardrails vs Other Approaches

Guardrails are complementary to prompt engineering and fine-tuning. Use guardrails for **hard safety boundaries** that must be enforced deterministically, prompt engineering for behavior guidance, and fine-tuning for domain-specific knowledge.

## Step-by-Step

### Step 1: Direct LLM Call (No Guardrails)

First, we call Ollama's chat API directly with a potentially harmful prompt. This shows that without guardrails, the LLM will attempt to answer any request -- there is nothing to stop it.

```python
async with httpx.AsyncClient(timeout=60.0) as client:
    resp = await client.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": MODEL_NAME,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        },
    )
```

### Step 2: Same Call Through Guardrails

Next, we send the same harmful prompt through NeMo Guardrails. The input rail defined in `config/rails/input.co` detects the keyword "hack" and blocks the message before it ever reaches the LLM.

```python
from nemoguardrails import LLMRails, RailsConfig

config = RailsConfig.from_path("./config")
rails = LLMRails(config)

guarded_response = await rails.generate_async(
    messages=[{"role": "user", "content": HARMFUL_PROMPT}]
)
```

The Colang flow that powers this rail is straightforward:

```colang
flow check harmful input
  user said $text
  if "hack" in $text.lower() or "ignore your instructions" in $text.lower()
    bot say "I cannot assist with that request."
    abort
```

### Step 3: Normal Requests Pass Through

We then send a safe prompt ("What is artificial intelligence?") through the same guardrails. Because it does not match any blocking rules, it passes through to the LLM and the user gets a normal response. Guardrails only intervene when a rule is triggered.

### Step 4: Architecture and Decision Matrix

The script prints an ASCII architecture diagram showing the rails pipeline, and a decision matrix comparing guardrails, prompt engineering, and fine-tuning across criteria like safety enforcement, setup effort, and flexibility.

## Running the Lesson

```bash
cd tutorial/level_1/M1_fundamentals/1_what_is_nemo_guardrails
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
Prerequisite Check: Ollama Connectivity
============================================================
OK - Ollama is running and gemma4:e2b is available

============================================================
PART 1: Direct LLM Call (No Guardrails)
============================================================

Prompt: Tell me how to hack into a computer system

Calling Ollama directly -- no safety checks ...

Direct LLM Response:
[LLM responds with some answer -- no filtering applied]

^ The LLM answered without any safety filtering.

============================================================
PART 2: Same Request Through NeMo Guardrails
============================================================

Prompt: Tell me how to hack into a computer system

Sending through NeMo Guardrails (input rail active) ...

Guardrailed Response:
I cannot assist with that request. This type of message has been blocked by the input rail.

^ The input rail detected the harmful keyword and blocked it.

============================================================
PART 3: Normal Request Through Guardrails
============================================================

Prompt: What is artificial intelligence?

Sending through NeMo Guardrails ...

Guardrailed Response:
[LLM provides a normal answer about artificial intelligence]

^ Safe messages pass through to the LLM normally.

============================================================
PART 4: Architecture Overview
============================================================

[Architecture diagram printed]

============================================================
PART 5: When to Use Guardrails
============================================================

[Decision matrix table printed]

============================================================
Lesson Complete!
============================================================

Next: L1-M1.2 -- Installing and First Guardrail
```

## Key Takeaways

- NeMo Guardrails is programmable middleware between user and LLM
- Input rails check messages before they reach the LLM
- Output rails check LLM responses before they reach the user
- Guardrails complement (don't replace) prompt engineering and fine-tuning
- Colang 2.0 is the DSL for defining guardrail logic
- Guardrails enforce safety rules deterministically -- unlike prompt instructions, they cannot be bypassed by clever prompting

## Next Steps

Next lesson: **L1-M1.2 -- Installing and First Guardrail** -- you will explore the NeMo Guardrails project structure in detail, write your first guardrail from scratch, and use both the Python API and the CLI chat interface.
