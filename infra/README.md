# NeMo Guardrails Tutorial - Infrastructure Setup

This directory contains a verification script that checks your local environment is ready for the NeMo Guardrails tutorial.

## Prerequisites

- **Python 3.10+** installed
- **uv** package manager installed ([install guide](https://docs.astral.sh/uv/getting-started/installation/))
- **Ollama** installed ([download](https://ollama.ai/download))

## Setup Steps

### 1. Install and Start Ollama

Download and install Ollama from https://ollama.ai/download, then start the server:

```bash
ollama serve &
```

Verify it is running by visiting http://localhost:11434 in your browser.

### 2. Pull the Model

Pull the default model used throughout the tutorial:

```bash
ollama pull gemma4:e2b
```

### 3. Run Verification

```bash
cd infra
uv sync
uv run python main.py
```

## Expected Output

When everything is configured correctly you should see:

```
============================================================
NeMo Guardrails Tutorial - Infrastructure Verification
============================================================

[1/3] Checking Ollama is running ...
PASS - Ollama is running at http://localhost:11434

[2/3] Checking gemma4:e2b model is available ...
PASS - Model gemma4:e2b is available

[3/3] Testing NeMo Guardrails with Ollama ...
PASS - NeMo Guardrails generated a response
Response: <model response>

============================================================
All checks passed. You are ready to start the tutorial.
============================================================
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Ollama not running | Run `ollama serve &` |
| Model not found | Run `ollama pull gemma4:e2b` |
| NeMo Guardrails error | Check that `uv sync` completed without errors |
| Timeout on generation | The first request may take longer while the model loads |
