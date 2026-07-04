# NeMo Guardrails Tutorial Project

## Purpose

This is a two-level tutorial for NVIDIA NeMo Guardrails — the AI safety framework for adding programmable guardrails to LLM applications. NeMo Guardrails provides a middleware layer between user and LLM, using its domain-specific language (Colang 2.0) to define conversation flows, safety rules, and content filtering.

The tutorial is structured in two progressive levels:
- **Level 1 — Essentials**: Understand guardrails, write Colang rules, implement input/output rails, configure and integrate (~6.75-7.75 hours).
- **Level 2 — Practitioner**: Advanced safety patterns, production deployment, OpenShift AI integration (~4.75-5.25 hours).

The full syllabus lives in `syllabus.md` — always consult it for module structure, lesson topics, deliverables, and time estimates before creating or modifying any lesson.

## Technical Stack

- **NeMo Guardrails**: Latest (`nemoguardrails` Python package)
- **Python**: 3.10+
- **Package Manager**: `uv` (every lesson is a standalone `uv` project)
- **LLM Backend**: Ollama (primary, local dev) or vLLM
- **Model**: `ollama/gemma4:e2b` (default for generation)
- **Language**: Colang 2.0 (DSL for defining guardrail logic)
- **Safety Models**: Llama Guard, Hugging Face toxicity classifiers (as needed)

## Project Layout

```
syllabus.md                         # Master syllabus — the source of truth
infra/                              # Local setup: Ollama + NeMo Guardrails verification
  main.py                           #   Verification script
  pyproject.toml                    #   uv project with nemoguardrails dependency
  README.md                         #   Setup guide
tutorial/
  level_1/                          # Level 1: Essentials
    M1_fundamentals/
      1_what_is_nemo_guardrails/
      2_installing_first_guardrail/
    M2_colang/
      1_colang_language_basics/
      2_advanced_colang_patterns/
    M3_input_output_rails/
      1_input_rails/
      2_output_rails/
      3_retrieval_rails/
      4_dialog_rails/
    M4_configuration_integration/
      1_configuration_deep_dive/
      2_python_api_integration/
  level_2/                          # Level 2: Practitioner
    M1_advanced_safety/
      1_multi_layer_safety/
      2_custom_safety_classifiers/
      3_guardrails_for_ai_agents/
      4_red_teaming_guardrails/
    M2_production_openshift/
      1_containerized_deployment/
      2_guardrails_orchestrator/
      3_monitoring_and_metrics/
```

Each lesson is a self-contained directory:
```
N_lesson_name/
  pyproject.toml        # uv project — declares dependencies
  main.py               # Working code (the lesson implementation)
  README.md             # Lesson guide with explanation, steps, expected output
  .gitignore            # Ignore .venv, __pycache__
  config/               # NeMo Guardrails configuration (most lessons)
    config.yml          #   Main configuration (model, rails)
    rails/              #   Colang flow definitions
      input.co          #     Input rail flows
      output.co         #     Output rail flows
    prompts.yml         #   Custom safety prompts (optional)
```

## Starting Infrastructure

```bash
# Start Ollama (if not already running)
ollama serve &

# Pull the model
ollama pull gemma4:e2b

# Verify setup
cd infra
uv sync
uv run python main.py
```

| Service | URL |
|---------|-----|
| Ollama | http://localhost:11434 |

## Running a Lesson

```bash
cd tutorial/<level>/<module>/<lesson>
uv sync
uv run python main.py
```

## Key Commands

- `uv init` — scaffold a new lesson project
- `uv add <package>` — add a dependency
- `uv run python main.py` — run the lesson code
- `nemoguardrails chat --config config/` — interactive chat with guardrails
- `nemoguardrails server --config config/` — start guardrails server

## Rules

Modular instructions are in `.claude/rules/`. Read them — they cover:
- `tutorial-structure.md` — two-level layout and file conventions
- `coding-standards.md` — Python style for tutorial code
- `nemo-guardrails-patterns.md` — NeMo Guardrails APIs, Colang 2.0, and patterns to use
- `references.md` — where to find source code, docs, and documentation
- `lesson-content.md` — how to write README.md guides
