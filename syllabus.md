# NeMo Guardrails Tutorial: Syllabus

## Purpose

Learn NVIDIA NeMo Guardrails — the AI safety framework for adding programmable guardrails to LLM applications. This sub-tutorial covers NeMo Guardrails independently before you deploy it on OpenShift AI for production AI safety.

## Why a Separate Tutorial?

NeMo Guardrails uses its own domain-specific language (Colang 2.0) for defining conversation flows and safety rules. Understanding Colang, rail configurations, and the guardrails architecture is essential before integrating guardrails into OpenShift AI model endpoints via the Guardrails Orchestrator.

## Target Audience

- Developers building safe AI applications
- Anyone preparing for OpenShift AI L3-M1 (AI Agent Governance)

## Technical Stack

- **NeMo Guardrails**: Latest (`nemoguardrails` Python package)
- **Python**: 3.10+
- **Package Manager**: `uv`
- **LLM Backend**: Ollama or vLLM (local), OpenAI-compatible API
- **Language**: Colang 2.0 (domain-specific language for guardrails)

## Reference Sources

- **NeMo Guardrails Documentation**: https://docs.nvidia.com/nemo/guardrails/
- **NeMo Guardrails GitHub**: https://github.com/NVIDIA/NeMo-Guardrails
- **Colang 2.0 Language Guide**: https://docs.nvidia.com/nemo/guardrails/colang_2/
- **OpenShift AI Guardrails**: https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/enabling_ai_safety_with_guardrails/

---

# LEVEL 1 — ESSENTIALS

*Goal: Understand guardrails, write Colang rules, implement input/output rails.*
*Estimated time: ~6.75-7.75 hours*

---

## L1-M1: Guardrails Fundamentals

### L1-1.1 — What is NeMo Guardrails?
**Duration:** 30 min
**Topics:**
- The problem: LLMs can produce harmful, off-topic, or incorrect outputs
- NeMo Guardrails: programmable middleware between user and LLM
- Guardrail types:
  - **Input rails**: check/filter user messages before sending to LLM
  - **Output rails**: check/filter LLM responses before returning to user
  - **Dialog rails**: control conversation flow
  - **Retrieval rails**: filter RAG context before injection
- Architecture: user → input rails → LLM → output rails → user
- Colang 2.0: DSL for defining guardrail logic
- When to use guardrails vs prompt engineering vs fine-tuning

**Deliverables:**
- Architecture diagram
- Decision matrix: guardrails vs prompt engineering vs fine-tuning for safety

---

### L1-1.2 — Installing and First Guardrail
**Duration:** 45 min
**Topics:**
- Installation: `pip install nemoguardrails`
- Project structure:
  ```
  config/
    config.yml          # Main configuration
    rails/
      input.co          # Input rail definitions (Colang)
      output.co         # Output rail definitions (Colang)
    prompts.yml         # Custom prompts for safety checks
  ```
- `config.yml`: model configuration, rails activation
- Running: `nemoguardrails server --config config/`
- Python API: `RailsConfig`, `LLMRails`
- First guardrail: blocking profanity in user input
- CLI chat: `nemoguardrails chat --config config/`

**Deliverables:**
- NeMo Guardrails running with a basic input rail
- Profanity blocked in chat

---

## L1-M2: Colang 2.0

### L1-2.1 — Colang Language Basics
**Duration:** 1 hour
**Topics:**
- Colang 2.0: event-driven language for conversation control
- Core concepts:
  - **Flows**: sequences of events (`user said`, `bot said`, actions)
  - **Events**: things that happen (`user said "hello"`, `bot refuse to respond`)
  - **Actions**: things the system does (`generate response`, `check input`)
  - **Variables**: `$variable` for state
- Flow syntax:
  ```colang
  define flow greeting
    user said "hello"
    bot said "Hello! How can I help you?"
  ```
- Pattern matching: regex, intent-based, keyword-based
- Flow priority and ordering
- Built-in events and actions

**Deliverables:**
- 5+ Colang flows for basic conversation control
- Understanding of event-flow model

---

### L1-2.2 — Advanced Colang Patterns
**Duration:** 45 min
**Topics:**
- Conditional flows: `if`, `else`, `when`
- Looping flows: `while`, `repeat`
- Sub-flows: composing flows from smaller flows
- `any` and `all` combinators for parallel event matching
- Variables and state management across turns
- Custom actions: calling Python functions from Colang
- Guardrail-specific patterns:
  - Topic control: keeping conversation on-topic
  - Jailbreak detection: recognizing prompt injection attempts
  - PII filtering: detecting and masking personal information

**Deliverables:**
- Complex Colang flows: topic control, jailbreak detection
- Custom action calling Python for PII detection

---

## L1-M3: Input and Output Rails

### L1-3.1 — Input Rails
**Duration:** 45 min
**Topics:**
- Input rail pipeline: what happens before the LLM sees the message
- Built-in input rails:
  - Content moderation (toxicity, violence, sexual content)
  - Jailbreak detection (prompt injection, role-playing attacks)
  - Topic control (reject off-topic questions)
  - PII detection (mask or reject messages with personal data)
- Custom input rails: writing Colang flows for domain-specific filtering
- LLM-based classification: using a safety model to classify inputs
- Rejected message handling: what to tell the user

**Deliverables:**
- Input rails configured for: jailbreak, toxicity, off-topic, PII
- Custom domain-specific input rail

---

### L1-3.2 — Output Rails
**Duration:** 45 min
**Topics:**
- Output rail pipeline: what happens after the LLM generates a response
- Built-in output rails:
  - Hallucination detection (factual checking against context)
  - Sensitive topic filtering
  - Response quality checks
  - Content policy enforcement
- Custom output rails: domain-specific response validation
- Self-check: using the LLM itself to evaluate its own output
- Fallback responses: what to return when output is blocked
- Performance impact: output rails add latency

**Deliverables:**
- Output rails configured for: hallucination, sensitive topics
- Custom output rail for domain-specific validation

---

### L1-3.3 — Retrieval Rails (RAG Safety)
**Duration:** 30 min
**Topics:**
- Retrieval rails: filtering RAG context before injection
- Use cases:
  - Removing sensitive information from retrieved documents
  - Checking relevance of retrieved context
  - Preventing context poisoning attacks
- Integration with RAG pipelines
- Configuration in `config.yml`

**Deliverables:**
- Retrieval rails filtering sensitive content from RAG context

---

### L1-3.4 — Dialog Rails
**Duration:** 45 min
**Topics:**
- Dialog rails: controlling conversation flow beyond single-turn input/output
- Canonical forms: mapping diverse user expressions to normalized intents
- Multi-turn dialog management with Colang flows
- Topic steering: guiding conversations to stay on-topic across turns
- Conversation state management: tracking what topics have been discussed
- Example: building a customer service bot that stays on-topic across 5+ turns

**Deliverables:**
- Dialog rails for multi-turn conversation control
- Topic steering demonstration

---

## L1-M4: Configuration and Integration

### L1-4.1 — Configuration Deep Dive
**Duration:** 30 min
**Topics:**
- `config.yml` structure:
  - Model configuration (which LLM, parameters)
  - Rails configuration (which rails to enable)
  - Prompts configuration (custom safety prompts)
- Multiple model support: main model + safety model
- Using a smaller/faster model for safety checks
- Prompt templates: customizing safety check prompts
- Logging and debugging: understanding why a message was blocked

**Deliverables:**
- Optimized configuration: fast safety model + main chat model
- Debug logging showing rail execution

---

### L1-4.2 — Python API Integration
**Duration:** 30 min
**Topics:**
- `RailsConfig.from_path()`: loading configuration
- `LLMRails`: the main guardrails engine
- `rails.generate()`: guarded inference
- `rails.generate_async()`: async guarded inference
- Integration with FastAPI/Flask for serving
- Integration with LangChain: `NeMoGuardrailsRunnable`
- Streaming with guardrails

**Deliverables:**
- FastAPI app with NeMo Guardrails middleware
- LangChain integration example

---

### Level 1 Summary

| Module | Lessons | Estimated Time |
|--------|---------|---------------|
| M1: Fundamentals | 2 lessons | ~1.25 hours |
| M2: Colang 2.0 | 2 lessons | ~1.75 hours |
| M3: Input & Output Rails | 4 lessons | ~2.75 hours |
| M4: Configuration & Integration | 2 lessons | ~1 hour |
| **Total** | **10 lessons** | **~6.75-7.75 hours** |

---

# LEVEL 2 — PRACTITIONER

*Goal: Advanced safety patterns, production deployment, OpenShift AI integration.*
*Estimated time: ~4.75-5.25 hours*

---

## L2-M1: Advanced Safety Patterns

### L2-1.1 — Multi-Layer Safety Architecture
**Duration:** 45 min
**Topics:**
- Defense in depth: combining multiple safety layers
- Architecture: input rails → dialog rails → retrieval rails → output rails
- Complementary techniques:
  - Statistical classifiers (fast, cheap, but limited)
  - LLM-based judges (flexible, but slow and costly)
  - Rule-based filters (deterministic, fast)
- Balancing safety vs user experience: over-blocking is a problem too
- Measuring safety: red team testing, false positive rates

**Deliverables:**
- Multi-layer safety configuration
- False positive analysis

---

### L2-1.2 — Custom Safety Classifiers
**Duration:** 45 min
**Topics:**
- Building custom classifiers for domain-specific safety
- Training a small classifier for input/output classification
- Integrating custom classifiers as Colang actions
- Hugging Face safety models (toxicity, hate speech)
- Llama Guard integration for content classification
- Performance optimization: classifier vs LLM-based checks

**Deliverables:**
- Custom safety classifier integrated as a guardrail action

---

### L2-1.3 — Guardrails for AI Agents
**Duration:** 45 min
**Topics:**
- Applying guardrails to agent tool calls, not just chat
- Intercepting tool call decisions: should the agent be allowed to call this tool?
- Validating tool parameters: preventing injection via tool arguments
- Output validation for tool results: filtering sensitive data from tool outputs
- MCP integration: guardrails as a layer between agent and MCP servers
- Multi-agent safety: applying different guardrail configs per agent role

**Deliverables:**
- Guardrails protecting an agent's tool calls
- MCP-aware guardrails config

---

### L2-1.4 — Red Teaming Guardrails
**Duration:** 45 min
**Topics:**
- Systematic adversarial testing of guardrail configurations
- Attack categories: prompt injection, jailbreaking, role-playing, encoding tricks, indirect injection
- Building a red team test suite: 50+ adversarial prompts per category
- Measuring bypass rates: what percentage of attacks get through
- Iterating: strengthening guardrails based on red team results
- Automated red teaming with Garak (connecting to the EvalHub tutorial)
- False positive analysis: measuring over-blocking of legitimate requests

**Deliverables:**
- Red team test suite
- Bypass rate report
- False positive analysis

---

## L2-M2: Production and OpenShift AI

### L2-2.1 — Containerized Deployment
**Duration:** 30 min
**Topics:**
- Containerizing NeMo Guardrails
- Dockerfile best practices
- Health checks and readiness probes
- Configuration via environment variables and mounted configs
- Scaling: stateless guardrails server behind a load balancer

**Deliverables:**
- Containerized NeMo Guardrails deployment

---

### L2-2.2 — Guardrails Orchestrator on OpenShift AI
**Duration:** 45 min
**Topics:**
- Guardrails Orchestrator: OpenShift AI's middleware for model safety
- Architecture: client → Orchestrator → NeMo Guardrails + detectors → LLM
- Integration with TrustyAI detectors
- Integration with Llama Guard via Llama Stack
- Deploying guardrails for a served model on OpenShift AI
- Monitoring guardrail activations: Prometheus metrics
- Preview: full deployment covered in OpenShift AI L3-M1

**Deliverables:**
- Understanding of Guardrails Orchestrator architecture
- Configuration ready for OpenShift AI deployment

---

### L2-2.3 — Monitoring and Metrics
**Duration:** 30 min
**Topics:**
- Prometheus metrics for guardrail activations:
  - Rail trigger count by type (input/output/dialog/retrieval)
  - Blocked request rate
  - False positive rate (requires labeled data)
  - Latency impact per rail type
- Grafana dashboards for guardrail monitoring
- Alerting: spike in blocked requests (possible attack), spike in false positives (guardrails too aggressive)
- Logging: structured logs of what was blocked and why
- Continuous improvement: using monitoring data to tune guardrail sensitivity

**Deliverables:**
- Grafana dashboard showing guardrail metrics
- Alert rules configured

---

### Level 2 Summary

| Module | Lessons | Estimated Time |
|--------|---------|---------------|
| M1: Advanced Safety | 4 lessons | ~3 hours |
| M2: Production & OpenShift AI | 3 lessons | ~1.75 hours |
| **Total** | **7 lessons** | **~4.75-5.25 hours** |

---

# Complete Course Summary

| Level | Focus | Lessons | Time |
|-------|-------|---------|------|
| **Level 1 — Essentials** | Colang, input/output rails, configuration | 10 lessons | ~6.75-7.75 hours |
| **Level 2 — Practitioner** | Advanced patterns, production, OpenShift AI | 7 lessons | ~4.75-5.25 hours |
| **Total** | | **17 lessons** | **~11.5-13 hours** |
