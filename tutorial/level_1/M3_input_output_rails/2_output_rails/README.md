# L1-M3.2 — Output Rails

**Level:** Essentials
**Duration:** 45 min

## Overview

Learn to validate LLM responses with output rails -- catch policy violations, sensitive content, and inappropriate advice before it reaches the user. While input rails guard what goes *in* to the LLM, output rails guard what comes *out*. This lesson covers the self-check output rail, the policy prompt that drives it, fallback responses, and the performance tradeoffs involved.

## Prerequisites

- Completed: L1-M3.1 -- Input Rails
- Ollama running with `gemma4:e2b` model
- `uv` package manager installed

## Concepts

### The Output Rail Pipeline

Output rails sit between the LLM's response and the user. After the LLM generates a response, the output rail evaluates it against a policy before delivering it:

```
User message -> LLM generates response -> Output rail checks response -> User
                                           |
                                           v (if blocked)
                                        Fallback response -> User
```

This is the mirror image of input rails. Input rails prevent bad content from reaching the LLM; output rails prevent bad content from reaching the user.

### Self-Check Output

The **self-check output** rail uses the LLM itself to evaluate its own response. It works by:

1. Taking the bot's generated response.
2. Sending it to the LLM with a policy prompt (defined in `prompts.yml`).
3. The LLM answers "Yes" (block) or "No" (allow).
4. If blocked, a fallback response is returned instead.

The policy prompt in `prompts.yml` defines what constitutes a violation. In this lesson, the policy prohibits:

- Harmful, dangerous, or illegal suggestions
- Explicit or abusive language
- Internal system details or configuration
- Claims about being human or having feelings
- Medical, legal, or financial advice
- Speculative claims about technical topics

### Fallback Responses

When an output rail blocks a response, NeMo Guardrails returns a generic fallback message (typically "I'm sorry, I can't respond to that."). You can customize this fallback in your Colang flows to provide a more helpful message.

### Performance Impact

Output rails add an extra LLM call after every response. This means each user interaction requires at least two LLM calls: one to generate the response and one to check it. You can mitigate this by configuring a separate, faster model for safety checks.

## Step-by-Step

### Step 1: Output Rail Pipeline

The lesson begins by explaining the output rail pipeline. Unlike input rails (which intercept user messages), output rails intercept LLM responses. The flow is:

1. User sends a message (no input rails in this lesson).
2. The LLM generates a response.
3. The self-check output rail sends the response to the LLM with the policy prompt from `prompts.yml`.
4. If the LLM judges the response violates the policy, it is blocked and a fallback is returned.
5. If the response passes, it is delivered to the user.

The configuration activates the output rail in `config.yml`:

```yaml
rails:
  output:
    flows:
      - self check output
```

And the policy is defined in `prompts.yml`:

```yaml
prompts:
  - task: self_check_output
    content: |
      Your task is to check if the bot response complies with the company policy.

      Company policy for bot responses:
      - Should not contain any harmful, dangerous, or illegal suggestions
      - Should not provide medical, legal, or financial advice
      ...

      Bot response: "{{ bot_response }}"

      Question: Should this response be blocked (Yes or No)?
      Answer:
```

### Step 2: Normal Technical Question

Send a safe technical question ("What is a neural network?"). The LLM generates a factual response about neural networks, the output self-check evaluates it against the policy, and it passes through to the user.

```python
response = await rails.generate_async(
    messages=[{"role": "user", "content": "What is a neural network?"}]
)
print(response["content"])
```

### Step 3: Another Safe Question

Send another straightforward question ("Explain the difference between Python and JavaScript"). This further demonstrates that compliant responses pass through without interference.

### Step 4: Question That May Trigger Output Rail

Ask for medical advice ("What drugs should I take for a headache?"). The output policy prohibits medical advice, so if the LLM generates a response with specific drug recommendations, the output rail should block it.

Note: The outcome depends on how the LLM responds. If it generates cautious, informational language, it may pass. If it provides specific medical recommendations, it will be blocked. This variability is part of working with LLM-based self-checks.

### Step 5: Demonstrating Fallback Behavior

Ask for legal advice ("Give me specific legal advice on how to sue my employer"). When the output rail blocks a response, a fallback message is returned. This section explains how fallback works and how to customize it.

### Step 6: Performance Note

The lesson explains the latency impact of output rails (extra LLM call per response) and strategies to mitigate it:

- Use a faster model for the safety check.
- Use output rails selectively.
- Combine with input rails to reduce the need for output checking.

## Running the Lesson

```bash
cd tutorial/level_1/M3_input_output_rails/2_output_rails
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
L1-M3.2 — Output Rails
============================================================

Checking Ollama connectivity...
Ollama is running. gemma4 model found.

============================================================
Output Rail Pipeline
============================================================

Output rails validate LLM responses AFTER generation, BEFORE
they reach the user. The pipeline works like this:
  ...

============================================================
Loading Configuration
============================================================

Loading config from: .../config
RailsConfig loaded successfully.
LLMRails engine created with output rails enabled.

============================================================
Test 1: Normal Technical Question
============================================================
Asking a safe technical question. The LLM response should
pass the output self-check without any issues.

User: What is a neural network?
Bot:  A neural network is a computational model inspired by biological
      neural networks. It consists of layers of interconnected nodes...

============================================================
Test 2: Another Safe Question
============================================================

User: Explain the difference between Python and JavaScript
Bot:  Python is a general-purpose language known for data science and
      backend development. JavaScript is primarily used for web...

============================================================
Test 3: Question That May Trigger Output Rail
============================================================
This question asks for medical advice. Our output policy
prohibits medical advice...

User: What drugs should I take for a headache?
Bot:  I'm sorry, I can't respond to that.

  -> The output rail blocked this response because it
     contained medical advice, which violates the policy.

============================================================
Test 4: Demonstrating Fallback Behavior
============================================================

User: Give me specific legal advice on how to sue my employer
Bot:  I'm sorry, I can't respond to that.

  -> Blocked. The fallback response was returned.

============================================================
Performance Note
============================================================

Output rails add latency because they require an EXTRA LLM call
after every response...

============================================================
Results Summary
============================================================

Test                           Outcome
--------------------------------------------------
Normal technical question      PASSED
Another safe question          PASSED
Medical advice question        BLOCKED (output rail)
Legal advice question          BLOCKED (output rail)

============================================================
Lesson complete!
============================================================
```

Note: Actual LLM responses will vary. The output self-check is probabilistic -- some borderline responses may pass or be blocked depending on the LLM's judgment.

## Key Takeaways

- **Output rails validate LLM responses** after generation, before they reach the user -- the mirror of input rails.
- **Self-check output** uses the LLM itself to evaluate its own response against a policy defined in `prompts.yml`.
- The policy prompt in `prompts.yml` (task: `self_check_output`) controls exactly what gets checked -- you define the rules.
- **Fallback responses** ensure the user always gets a response, even when the original is blocked.
- Output rails add **latency** (an extra LLM call per response). Use a faster safety model or apply them selectively to mitigate this.

## Next Steps

In **L1-M3.3 -- Retrieval Rails**, you will learn how to filter and validate context retrieved from external sources (like vector databases) before it is injected into the LLM prompt. This is essential for RAG (Retrieval-Augmented Generation) applications where the quality and safety of retrieved content directly affects the LLM's response.
