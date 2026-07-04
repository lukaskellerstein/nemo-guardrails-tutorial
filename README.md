# NeMo Guardrails Tutorial

> A hands-on, two-level tutorial for NVIDIA NeMo Guardrails — the AI safety framework for adding programmable guardrails to LLM applications.

Learn to write Colang 2.0 rules, implement input/output/retrieval/dialog rails, build custom safety classifiers, red-team your guardrails, and deploy them in production on OpenShift AI. Each of the 17 lessons is a self-contained project you can run independently.

## Features

- **17 self-contained lessons** across 2 progressive levels (~11.5 hours total)
- **Colang 2.0** — the domain-specific language for defining guardrail logic
- **Four rail types** — input, output, retrieval, and dialog rails
- **Custom safety classifiers** — integrate HuggingFace toxicity models as guardrail actions
- **Agent safety** — guardrails for AI tool calls, parameter validation, output filtering
- **Red teaming** — 30+ adversarial prompts with bypass rate analysis
- **Production patterns** — containerization, OpenShift AI Orchestrator, Prometheus metrics

## Architecture

```mermaid
graph LR
    U[User Input] --> IR[Input Rails]
    IR -->|blocked| R1[Refusal Response]
    IR -->|passed| LLM[LLM Generation]
    LLM --> OR[Output Rails]
    OR -->|blocked| R2[Fallback Response]
    OR -->|passed| Resp[Response to User]

    subgraph NeMo Guardrails
        IR
        OR
    end

    style IR fill:#e67e22,color:#fff
    style OR fill:#e67e22,color:#fff
    style LLM fill:#3498db,color:#fff
```

## Quick Start

### Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) package manager
- [Ollama](https://ollama.ai) running locally

### Setup

```bash
# Start Ollama
ollama serve &

# Pull the model used throughout the tutorial
ollama pull gemma4:e2b

# Verify everything works
cd infra
uv sync
uv run python main.py
```

### Run Any Lesson

```bash
cd tutorial/level_1/M1_fundamentals/1_what_is_nemo_guardrails
uv sync
uv run python main.py
```

## Curriculum

### Level 1 — Essentials (~6.75 hours)

| Module | Lesson | Duration | Topics |
|--------|--------|----------|--------|
| **M1: Fundamentals** | 1.1 What is NeMo Guardrails? | 30 min | Architecture, rail types, guardrails vs prompt engineering |
| | 1.2 Installing and First Guardrail | 45 min | Project structure, config.yml, self-check input rail |
| **M2: Colang 2.0** | 2.1 Colang Language Basics | 1 hour | Flows, events, pattern matching, `activate` |
| | 2.2 Advanced Colang Patterns | 45 min | Conditionals, custom Python actions, PII detection |
| **M3: Rails** | 3.1 Input Rails | 45 min | Jailbreak detection, toxicity, off-topic, PII filtering |
| | 3.2 Output Rails | 45 min | Self-check output, sensitive topics, fallback responses |
| | 3.3 Retrieval Rails | 30 min | RAG safety, context filtering, content redaction |
| | 3.4 Dialog Rails | 45 min | Multi-turn control, canonical forms, topic steering |
| **M4: Integration** | 4.1 Configuration Deep Dive | 30 min | Multi-model config, logging, prompt customization |
| | 4.2 Python API Integration | 30 min | FastAPI server, LangChain `RunnableRails` |

### Level 2 — Practitioner (~4.75 hours)

| Module | Lesson | Duration | Topics |
|--------|--------|----------|--------|
| **M1: Advanced Safety** | 1.1 Multi-Layer Safety | 45 min | Defense in depth, keyword → pattern → LLM pipeline |
| | 1.2 Custom Safety Classifiers | 45 min | HuggingFace toxicity models, Llama Guard, performance |
| | 1.3 Guardrails for AI Agents | 45 min | Tool call validation, output filtering, MCP integration |
| | 1.4 Red Teaming Guardrails | 45 min | 30+ adversarial prompts, bypass rates, Garak |
| **M2: Production** | 2.1 Containerized Deployment | 30 min | Dockerfile, docker-compose, health checks |
| | 2.2 Guardrails Orchestrator | 45 min | OpenShift AI architecture, TrustyAI, CRDs |
| | 2.3 Monitoring and Metrics | 30 min | Prometheus metrics, Grafana dashboards, alerting |

## Project Structure

```
├── syllabus.md                          # Full curriculum
├── infra/                               # Setup verification
│   └── main.py                          # Checks Ollama + NeMo Guardrails
├── tutorial/
│   ├── level_1/
│   │   ├── M1_fundamentals/
│   │   │   ├── 1_what_is_nemo_guardrails/
│   │   │   └── 2_installing_first_guardrail/
│   │   ├── M2_colang/
│   │   │   ├── 1_colang_language_basics/
│   │   │   └── 2_advanced_colang_patterns/
│   │   ├── M3_input_output_rails/
│   │   │   ├── 1_input_rails/
│   │   │   ├── 2_output_rails/
│   │   │   ├── 3_retrieval_rails/
│   │   │   └── 4_dialog_rails/
│   │   └── M4_configuration_integration/
│   │       ├── 1_configuration_deep_dive/
│   │       └── 2_python_api_integration/
│   └── level_2/
│       ├── M1_advanced_safety/
│       │   ├── 1_multi_layer_safety/
│       │   ├── 2_custom_safety_classifiers/
│       │   ├── 3_guardrails_for_ai_agents/
│       │   └── 4_red_teaming_guardrails/
│       └── M2_production_openshift/
│           ├── 1_containerized_deployment/
│           ├── 2_guardrails_orchestrator/
│           └── 3_monitoring_and_metrics/
```

Each lesson directory contains:

```
N_lesson_name/
├── pyproject.toml     # Standalone uv project
├── main.py            # Working lesson code
├── README.md          # Lesson guide with concepts and steps
├── .gitignore
└── config/            # NeMo Guardrails configuration
    ├── config.yml     # Model and rails config
    ├── rails/         # Colang 2.0 flow definitions (.co)
    ├── prompts.yml    # Safety check prompts (optional)
    └── actions.py     # Custom Python actions (optional)
```

## Technical Stack

| Component | Technology |
|-----------|-----------|
| Guardrails Framework | [NeMo Guardrails](https://github.com/NVIDIA/NeMo-Guardrails) |
| Guardrail Language | Colang 2.0 |
| Python | 3.10+ |
| Package Manager | [uv](https://docs.astral.sh/uv/) |
| LLM Backend | [Ollama](https://ollama.ai) (local) |
| Default Model | `gemma4:e2b` |
| Safety Models | HuggingFace toxicity classifiers (Level 2) |
| Web Framework | FastAPI (integration lesson) |
| Production Platform | OpenShift AI (conceptual, Level 2) |

## Key Commands

```bash
# Run any lesson
cd tutorial/<level>/<module>/<lesson>
uv sync
uv run python main.py

# Interactive chat with guardrails (from a lesson directory)
nemoguardrails chat --config config/

# Start guardrails server
nemoguardrails server --config config/
```

## References

- [NeMo Guardrails Documentation](https://docs.nvidia.com/nemo/guardrails/)
- [NeMo Guardrails GitHub](https://github.com/NVIDIA/NeMo-Guardrails)
- [Colang 2.0 Language Guide](https://docs.nvidia.com/nemo/guardrails/colang_2/)
- [OpenShift AI Guardrails](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/enabling_ai_safety_with_guardrails/)
- [Garak LLM Vulnerability Scanner](https://github.com/NVIDIA/garak)
