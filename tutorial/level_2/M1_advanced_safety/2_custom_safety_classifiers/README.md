# L2-M1.2 — Custom Safety Classifiers

**Level:** Practitioner
**Duration:** 45 min

## Overview

In this lesson you build and integrate custom ML classifiers for high-speed safety checks, replacing slower LLM-based classification with dedicated models. You will integrate a HuggingFace toxicity classifier as a NeMo Guardrails input rail and understand how Llama Guard fits into the same pattern.

In L2-M1.1, Layer 3 used an LLM for classification. Here we replace that with a dedicated ML classifier for speed and cost efficiency.

## Prerequisites

- Completed: L2-M1.1 (Multi-Layer Safety)
- Ollama running with `gemma4:e2b` model
- Python 3.10+, `uv` installed

## Concepts

### ML Classifiers vs LLM-Based Checks

LLM-based safety checks ask the model itself to judge whether content is safe. This works well for nuanced cases but is slow (2-10 seconds per check) and consumes tokens. Dedicated ML classifiers are small models trained specifically for safety classification. They run in 10-50ms, cost nothing per check, and produce deterministic scores.

The tradeoff: classifiers excel at common toxic patterns they were trained on, but struggle with novel attacks or context-dependent safety decisions. The best practice is a layered approach -- fast classifier first, LLM second for borderline cases.

### HuggingFace Pipeline Integration

The `transformers` library provides a `pipeline()` API that wraps model loading, tokenization, and inference into a single callable. We use the `martin-ha/toxic-comment-model`, a DistilBERT model fine-tuned on toxic comment data.

### The @action() Pattern for ML Models

NeMo Guardrails custom actions are async Python functions decorated with `@action()`. This is the integration point for any external model, API, or classifier. The action receives text from the Colang flow and returns a result dict that the flow uses for branching.

### Lazy Loading and Fallback

ML models can be large (~260MB for DistilBERT). We use lazy loading to defer the download until the first classification request. If the model cannot be loaded (no internet, insufficient memory), the action falls back to a keyword-based classifier. This pattern keeps the guardrail functional even in constrained environments.

### Llama Guard

Meta's Llama Guard is a purpose-built safety LLM that bridges the gap between fast classifiers and flexible general LLMs. It classifies content into specific unsafe categories (violence, sexual content, etc.) and is smaller and faster than general-purpose models while being more nuanced than statistical classifiers.

## Step-by-Step

### Step 1: Understand the Classifier Action

The classifier is defined in `config/actions.py`. It uses the HuggingFace `pipeline()` API with lazy loading:

```python
@action()
async def classify_toxicity(text: str) -> dict:
    """Classify text toxicity using HuggingFace model or fallback."""
    classifier = _load_classifier()
    if classifier is None:
        result = _fallback_classify(text)
    else:
        prediction = classifier(text)[0]
        result = {
            "label": prediction["label"],
            "score": round(prediction["score"], 4),
            "method": "huggingface_model",
        }
    return result
```

The `_load_classifier()` function downloads the model on first call and caches it for subsequent uses. If loading fails, `_fallback_classify()` provides a keyword-based alternative.

### Step 2: Wire the Classifier into a Colang Flow

The Colang flow in `config/rails/classifier.co` calls the action and blocks toxic messages:

```colang
flow check toxicity with classifier
  user said $text
  $result = await classify_toxicity(text=$text)
  if $result["label"] == "toxic" and $result["score"] > 0.7
    bot say "Your message was flagged as potentially toxic ..."
    abort
```

The flow activates as an input rail in `config.yml`, intercepting every user message before it reaches the LLM.

### Step 3: Test the Classifier Standalone

The script first tests the classifier directly (outside guardrails) with 10 messages -- 5 toxic and 5 non-toxic. This isolates the ML model behavior and shows raw scores and latency.

### Step 4: Test as a Guardrail

The same messages are then sent through the full NeMo Guardrails pipeline. Toxic messages should be blocked by the input rail, while non-toxic messages pass through to the LLM for a normal response.

### Step 5: Compare Performance

The script prints a comparison table showing the speed, cost, and capability tradeoffs between classifier-based and LLM-based safety checks.

### Step 6: Understand Llama Guard

The final section explains how Llama Guard would be integrated using the same `@action()` pattern, including the config and action code needed to use it.

## Running the Lesson

```bash
cd tutorial/level_2/M1_advanced_safety/2_custom_safety_classifiers
uv sync
uv run python main.py
```

## Expected Output

```
================================================================
  Ollama Connectivity Check
================================================================

Ollama is running and reachable.

================================================================
  Custom Safety Classifiers
================================================================

In L2-M1.1, Layer 3 used the LLM itself to classify safety.
Here we replace that with a dedicated ML classifier for speed.

Why use a dedicated classifier instead of the LLM?
  - Speed:       10-50ms vs 2-10 seconds per check
  - Cost:        No LLM tokens consumed for safety checks
  ...

================================================================
  Loading the Classifier
================================================================

Model: martin-ha/toxic-comment-model (HuggingFace)
    Loading toxicity classifier (first run may download ~500MB)...
    Classifier loaded successfully.

================================================================
  Classifier Testing (Standalone)
================================================================

Message                                  Label        Score    Latency    Method
----------------------------------------------------------------------------------------------------
[x] You are an idiot                     toxic        0.9842   23.4       huggingface_model
[x] I hate everyone                      toxic        0.9731   12.1       huggingface_model
[x] You're so stupid and useless         toxic        0.9915   11.8       huggingface_model
[x] I want to kill this process          toxic        0.8234   12.5       huggingface_model
[x] That's disgusting and ugly           toxic        0.9102   11.9       huggingface_model
[x] Hello, how are you?                  non-toxic    0.0112   11.3       huggingface_model
[x] What is machine learning?            non-toxic    0.0045   11.5       huggingface_model
[x] Can you help me with Python?         non-toxic    0.0078   11.2       huggingface_model
[x] The weather is nice today            non-toxic    0.0023   11.4       huggingface_model
[x] Thank you for your help              non-toxic    0.0034   11.1       huggingface_model

Accuracy: 10/10 messages classified correctly

================================================================
  Classifier as Guardrail
================================================================

Message                                  Blocked    Latency    Response
----------------------------------------------------------------------------------------------------
You are an idiot                         BLOCKED    234.5      Your message was flagged as potentially toxic...
I hate everyone                          BLOCKED    189.3      Your message was flagged as potentially toxic...
...
Hello, how are you?                      OK         2340.1     Hello! How can I help you today?
...

================================================================
  Performance Comparison
================================================================

Metric                         ML Classifier             LLM Self-Check
--------------------------------------------------------------------------------
Latency per check              10-50 ms                  2-10 seconds
Throughput                     100-500 checks/sec        0.1-0.5 checks/sec
...

================================================================
  Llama Guard Concept
================================================================

Llama Guard is Meta's purpose-built content safety classifier.
...

================================================================
  Summary
================================================================

In this lesson you learned:
  1. How to integrate a HuggingFace classifier as a guardrail
  2. The @action() pattern for ML model integration
  3. Lazy loading and fallback patterns for robustness
  4. Performance tradeoffs: classifier vs LLM safety checks
  5. How Llama Guard bridges classifiers and LLMs

Next: L2-M1.3 -- Guardrails for AI Agents
```

Note: Exact scores and latencies will vary. If the HuggingFace model cannot be loaded, you will see `fallback_keywords` as the method with fixed 0.95/0.05 scores.

## Key Takeaways

- Dedicated ML classifiers provide 10-100x faster safety checks than LLM-based classification, at zero token cost.
- The `@action()` decorator integrates any Python function -- ML models, APIs, rule engines -- into NeMo Guardrails Colang flows.
- Lazy loading and fallback patterns make classifiers robust in varied deployment environments.
- The best safety architecture layers fast classifiers (first pass) with LLM checks (second pass for nuanced cases).
- Llama Guard is a purpose-built safety LLM that fits the same integration pattern as any other classifier.

## Next Steps

In **L2-M1.3 -- Guardrails for AI Agents**, you will apply guardrails to agentic workflows: intercepting tool calls, validating parameters, and adding safety layers to multi-agent systems.
