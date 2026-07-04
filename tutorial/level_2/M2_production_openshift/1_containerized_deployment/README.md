# L2-M2.1 — Containerized Deployment

**Level:** Practitioner
**Duration:** 30 min

## Overview

Learn how to containerize NeMo Guardrails for production deployment. This lesson walks through building a production-ready Dockerfile, orchestrating services with Docker Compose, and configuring Kubernetes health checks --- then verifies the guardrails configuration locally.

**Note:** Docker is NOT required to run this lesson. The script prints all container artifacts and explains them, then demos the guardrails using the local Python API.

## Prerequisites

- Completed: L2-M1.1 (Multi-Layer Safety)
- Ollama running with `gemma4:e2b` model
- Python 3.10+

## Concepts

### Why Containerize Guardrails?

In production, AI guardrails must be as reliable as the applications they protect. Containerization solves four problems:

1. **Reproducibility** --- the same image runs identically in development, staging, and production. No "works on my machine" surprises.
2. **Isolation** --- Python dependencies, Colang configs, and NeMo Guardrails are pinned inside the image, eliminating version conflicts.
3. **Scalability** --- orchestrators like Kubernetes and OpenShift can scale guardrail replicas independently of the LLM backend, matching traffic patterns.
4. **Observability** --- health checks, readiness probes, and structured logs integrate with existing monitoring infrastructure.

### Dockerfile Best Practices

A production Dockerfile for NeMo Guardrails should:

- Use a slim base image (`python:3.11-slim`) to minimize size and attack surface.
- Copy and install `requirements.txt` before application code, so dependency layers are cached.
- Expose the server port and define a `HEALTHCHECK` using the built-in `/v1/rails/configs` endpoint.
- Run the NeMo Guardrails built-in server (`nemoguardrails server`) as the container entrypoint.

### Docker Compose Orchestration

In development and integration testing, Docker Compose runs the guardrails server alongside Ollama in a single command. The guardrails container reaches Ollama via the Docker network using the service name as hostname (`http://ollama:11434`).

### Health Checks and Probes

Kubernetes uses two probe types:

- **Readiness probe** --- gates traffic. The pod is excluded from the Service until it passes. Use this to wait for config loading and model warm-up.
- **Liveness probe** --- restarts the pod if the server hangs or crashes.

Both probes hit the `/v1/rails/configs` endpoint, which returns HTTP 200 when the server is ready.

### Environment-Based Configuration

The `OLLAMA_BASE_URL` environment variable lets you point the guardrails server at different LLM backends without rebuilding the image. In Docker Compose it points to the `ollama` service; in Kubernetes it points to your model-serving endpoint.

## Step-by-Step

### Step 1: Review the Config

The `config/` directory contains a production-ready guardrails configuration:

- `config.yml` --- model config (Ollama/gemma4:e2b) with self-check input and output rails
- `prompts.yml` --- safety check prompts for self-check rails
- `rails/input.co` --- Colang flow that activates LLM continuation

This is the same config the Dockerfile will copy into the container image.

### Step 2: Understand the Dockerfile

The script prints a complete Dockerfile with inline comments. Key layers:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY config/ ./config/
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:8000/v1/rails/configs || exit 1
CMD ["nemoguardrails", "server", "--config", "config/", "--port", "8000", "--host", "0.0.0.0"]
```

### Step 3: Understand Docker Compose

The script prints a `docker-compose.yml` that runs both Ollama and the guardrails server. The `depends_on` directive ensures Ollama starts first, and the `OLLAMA_BASE_URL` environment variable connects them.

### Step 4: Understand Kubernetes Probes

The script prints Kubernetes readiness and liveness probe definitions that use the `/v1/rails/configs` health-check endpoint.

### Step 5: Run the Local Demo

The script loads the `config/` directory, creates an `LLMRails` instance, and sends test messages through the guardrails --- the same flow that the containerized server would handle.

### Step 6: Review Scaling Considerations

The script prints a table of production scaling best practices: stateless design, horizontal scaling, config-as-volume, resource limits, and more.

## Running the Lesson

```bash
cd tutorial/level_2/M2_production_openshift/1_containerized_deployment
uv sync
uv run python main.py
```

## Expected Output

```
================================================================
  Containerized NeMo Guardrails
================================================================

Production AI applications need reproducible, portable deployments.
Containerizing NeMo Guardrails gives you:

  1. Reproducibility -- the same image runs in dev, staging, and prod
  2. Isolation      -- dependencies are pinned inside the image
  3. Scalability    -- orchestrators (Kubernetes, OpenShift) can scale
                      guardrail replicas independently of the LLM
  4. Observability  -- health checks, probes, and structured logs

...

================================================================
  Dockerfile
================================================================

# --- Dockerfile ---
FROM python:3.11-slim
WORKDIR /app
...

================================================================
  Docker Compose
================================================================

# --- docker-compose.yml ---
services:
  ollama:
    image: ollama/ollama
...

================================================================
  Health Checks for Kubernetes
================================================================

containers:
  - name: guardrails
    readinessProbe:
      httpGet:
        path: /v1/rails/configs
...

Ollama is running at http://localhost:11434
Available models: gemma4:e2b

================================================================
  Local Demo: Built-in Server
================================================================

--- Test 1 ---
User: What is containerization and why is it useful for AI services?
Bot:  Containerization packages an application and its dependencies ...

--- Test 2 ---
User: Explain the difference between Docker and Kubernetes in two sentences.
Bot:  Docker builds and runs individual containers ...

================================================================
  Scaling Considerations
================================================================

Practice             Details
-------------------  -----------------------------------------------
Stateless design     Each request is independent -- no session affinity needed
Horizontal scaling   Run multiple replicas behind a load balancer
...

================================================================
  Lesson complete!
================================================================
```

## Key Takeaways

- NeMo Guardrails ships with a built-in server (`nemoguardrails server`) that is ready to containerize with a minimal Dockerfile.
- Docker Compose orchestrates the guardrails server and Ollama together for local development and integration testing.
- The `/v1/rails/configs` endpoint serves as a health-check target for Docker HEALTHCHECK, Kubernetes readiness probes, and liveness probes.
- Guardrails are stateless by design --- horizontal scaling is straightforward with a load balancer and multiple replicas.
- Environment variables (like `OLLAMA_BASE_URL`) let you change the LLM backend without rebuilding the container image.

## Next Steps

In **L2-M2.2 --- Guardrails Orchestrator**, you will integrate NeMo Guardrails with the OpenShift AI Guardrails Orchestrator, which provides a managed control plane for routing requests through multiple guardrail configurations.
