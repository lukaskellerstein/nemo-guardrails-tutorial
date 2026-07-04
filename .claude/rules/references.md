---
globs: ["tutorial/**"]
---

# Reference Sources

Always consult these sources when building lessons. Do NOT guess at APIs or Colang syntax — read the docs and source code first.

## NeMo Guardrails
- **GitHub**: https://github.com/NVIDIA/NeMo-Guardrails
- **Documentation**: https://docs.nvidia.com/nemo/guardrails/
- **Colang 2.0 Guide**: https://docs.nvidia.com/nemo/guardrails/colang_2/
- Check for the latest API signatures and Colang syntax before writing code

## Ollama
- **Website**: https://ollama.ai
- **Model library**: https://ollama.ai/library
- Default model: `gemma4:e2b`
- Used in NeMo Guardrails config as engine: ollama, model: gemma4:e2b

## Safety Models
- **Llama Guard**: Meta's content safety classifier (for advanced lessons)
- **Hugging Face toxicity models**: https://huggingface.co/models?search=toxicity
- **TrustyAI**: Red Hat's AI trustworthiness toolkit (for OpenShift AI integration)

## Red Teaming
- **Garak**: LLM vulnerability scanner for automated red teaming — https://github.com/NVIDIA/garak

## OpenShift AI (Level 2)
- **Guardrails Orchestrator**: https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/enabling_ai_safety_with_guardrails/
- Used for production deployment of NeMo Guardrails on OpenShift AI

## How to Use References

1. **Before implementing a lesson**: read the NeMo Guardrails docs to understand the relevant API, Colang syntax, or configuration
2. **Before using an API**: check the NeMo Guardrails source code to verify it exists and get the correct signature
3. **Colang 2.0 syntax**: always verify flow definitions, events, and actions against the Colang 2.0 guide
4. **Check for deprecations**: NeMo Guardrails is actively developed — verify APIs against the latest version
5. **Config YAML**: refer to NeMo Guardrails docs for available configuration options, rail types, and model settings
