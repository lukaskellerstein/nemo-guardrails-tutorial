---
globs: ["tutorial/**"]
---

# Tutorial Structure Rules

## Two-Level Architecture

The tutorial is organized in two progressive levels:

- **`tutorial/level_1/`** — Essentials: understand guardrails, write Colang rules, implement input/output rails, configure and integrate (~6.75-7.75 hours)
- **`tutorial/level_2/`** — Practitioner: advanced safety patterns, production deployment, OpenShift AI integration (~4.75-5.25 hours)

Always consult `syllabus.md` for the full module/lesson breakdown.

## Lesson Directory Convention

Every lesson lives in `tutorial/<level>/<module>/<lesson>/` and contains exactly:

1. **`pyproject.toml`** — standalone `uv` project. Use `[project]` with `name`, `version`, `description`, `requires-python`, and `dependencies`.
2. **`main.py`** — the working lesson code. This is the primary deliverable.
3. **`README.md`** — lesson guide (see `lesson-content.md` rule for format).
4. **`.gitignore`** — always ignore: `.venv/`, `__pycache__/`, `*.pyc`, `.python-version`, `results/`.

Most lessons also include:
- **`config/`** — NeMo Guardrails configuration directory:
  - **`config.yml`** — main configuration (model, rails activation)
  - **`rails/`** — Colang flow definitions (`.co` files)
  - **`prompts.yml`** — custom safety prompts (optional)

## Directory Structure

```
syllabus.md                         # Master syllabus — source of truth
tutorial/
  level_1/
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
  level_2/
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

## pyproject.toml Template

```toml
[project]
name = "nemo-guardrails-tutorial-L<level>-M<module>-<lesson>"
version = "0.1.0"
description = "<Lesson title from syllabus>"
requires-python = ">=3.10"

[project.dependencies]
nemoguardrails = ">=0.10"
# Add lesson-specific deps here
```

## .gitignore Template

```
.venv/
__pycache__/
*.pyc
.python-version
results/
```

## Principles

- Each lesson must be fully self-contained — a user should be able to `cd` into it, run `uv sync && uv run python main.py`, and see results.
- Most lessons should include a `config/` directory with working guardrails configuration.
- Print meaningful output to the console so the user sees what's happening.
- Keep `main.py` under ~200 lines. If a lesson needs helper code, put it in a separate module within the same directory.
- Level 1 lessons should be concise and focused on one guardrails concept.
- Level 2 lessons can be longer and build multi-step production scenarios.
- Include Colang `.co` files for lessons that define guardrail flows.
