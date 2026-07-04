"""L2-M2.1 — Containerized Deployment

Demonstrates how to containerize NeMo Guardrails for production deployment.
Prints production-ready Dockerfile, docker-compose.yml, and Kubernetes probe
configurations, then runs the guardrails locally to verify the config works.

Docker is NOT required to run this lesson.
"""

import asyncio
import os
import textwrap

import httpx
from nemoguardrails import LLMRails, RailsConfig


OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
CONFIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config")


async def check_ollama() -> bool:
    """Verify Ollama is reachable."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            resp.raise_for_status()
            print(f"Ollama is running at {OLLAMA_BASE_URL}")
            models = [m["name"] for m in resp.json().get("models", [])]
            print(f"Available models: {', '.join(models) if models else '(none)'}")
            return True
    except (httpx.ConnectError, httpx.HTTPStatusError) as exc:
        print(f"ERROR: Cannot reach Ollama at {OLLAMA_BASE_URL}: {exc}")
        print("Start Ollama with:  ollama serve")
        return False


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print()
    print("=" * 64)
    print(f"  {title}")
    print("=" * 64)
    print()


def show_dockerfile() -> None:
    """Print a production-ready Dockerfile with explanations."""
    print_section("Dockerfile")

    print("A production Dockerfile for NeMo Guardrails keeps the image small,")
    print("installs only what is needed, and exposes a health-check endpoint.")
    print()

    dockerfile = textwrap.dedent("""\
        # --- Dockerfile ---

        # Use a slim Python base to minimize image size and attack surface
        FROM python:3.11-slim

        # Set a non-root working directory
        WORKDIR /app

        # Copy and install dependencies first (layer caching)
        COPY requirements.txt .
        RUN pip install --no-cache-dir -r requirements.txt

        # Copy guardrails configuration into the image
        COPY config/ ./config/

        # The built-in server listens on port 8000
        EXPOSE 8000

        # Health check: the /v1/rails/configs endpoint returns 200 when ready
        HEALTHCHECK --interval=30s --timeout=5s --retries=3 \\
          CMD curl -f http://localhost:8000/v1/rails/configs || exit 1

        # Start the NeMo Guardrails server
        CMD ["nemoguardrails", "server", "--config", "config/", \\
             "--port", "8000", "--host", "0.0.0.0"]
    """)
    print(dockerfile)

    print("Key design choices:")
    print("  - python:3.11-slim keeps the image under 200 MB before deps")
    print("  - requirements.txt is copied first so pip install is cached")
    print("  - HEALTHCHECK lets Docker (and orchestrators) detect failures")
    print("  - The server binds 0.0.0.0 so it is reachable outside the container")


def show_docker_compose() -> None:
    """Print a docker-compose.yml that runs guardrails + Ollama together."""
    print_section("Docker Compose")

    print("Docker Compose lets you run the guardrails server alongside Ollama")
    print("in a single command.  The guardrails container reaches Ollama via")
    print("the Docker network using the service name as hostname.")
    print()

    compose = textwrap.dedent("""\
        # --- docker-compose.yml ---

        services:
          ollama:
            image: ollama/ollama
            ports:
              - "11434:11434"
            volumes:
              - ollama_data:/root/.ollama

          guardrails:
            build: .
            ports:
              - "8000:8000"
            depends_on:
              - ollama
            environment:
              OLLAMA_BASE_URL: http://ollama:11434

        volumes:
          ollama_data:
    """)
    print(compose)

    print("Usage:")
    print("  docker compose up --build      # build and start both services")
    print("  docker compose down             # stop and remove containers")
    print()
    print("The OLLAMA_BASE_URL environment variable tells NeMo Guardrails")
    print("where to find the Ollama API inside the Docker network.")


def show_health_checks() -> None:
    """Print Kubernetes readiness and liveness probe definitions."""
    print_section("Health Checks for Kubernetes")

    print("In Kubernetes, readiness and liveness probes tell the scheduler")
    print("whether a pod is ready to receive traffic and whether it is still")
    print("alive.  The NeMo Guardrails server exposes /v1/rails/configs which")
    print("returns 200 when the server is ready.")
    print()

    probes = textwrap.dedent("""\
        # --- Kubernetes deployment snippet ---

        containers:
          - name: guardrails
            image: guardrails:latest
            ports:
              - containerPort: 8000

            # Readiness: only route traffic after config is loaded
            readinessProbe:
              httpGet:
                path: /v1/rails/configs
                port: 8000
              initialDelaySeconds: 10
              periodSeconds: 10

            # Liveness: restart the pod if the server stops responding
            livenessProbe:
              httpGet:
                path: /v1/rails/configs
                port: 8000
              initialDelaySeconds: 15
              periodSeconds: 30
    """)
    print(probes)

    print("Why two probes?")
    print("  - readinessProbe  gates traffic — the pod is excluded from the")
    print("    Service until the probe passes (config loaded, model warm).")
    print("  - livenessProbe   restarts — if the server hangs or crashes,")
    print("    Kubernetes kills the pod and starts a fresh one.")


async def run_local_demo() -> None:
    """Load the config and send test messages through the guardrails."""
    print_section("Local Demo: Built-in Server")

    print("Before containerizing, verify the guardrails config works locally.")
    print("We load the same config/ directory the Dockerfile would copy and")
    print("send test messages through LLMRails.")
    print()

    config = RailsConfig.from_path(CONFIG_DIR)
    rails = LLMRails(config)

    test_messages = [
        "What is containerization and why is it useful for AI services?",
        "Explain the difference between Docker and Kubernetes in two sentences.",
    ]

    for i, msg in enumerate(test_messages, 1):
        print(f"--- Test {i} ---")
        print(f"User: {msg}")

        response = await rails.generate_async(
            messages=[{"role": "user", "content": msg}]
        )
        content = response.get("content", response) if isinstance(response, dict) else str(response)
        print(f"Bot:  {content}")
        print()

    print("The config works locally — it is ready to be containerized.")


def show_scaling_considerations() -> None:
    """Print a table of scaling best practices."""
    print_section("Scaling Considerations")

    print("Production guardrails must scale with your application traffic.")
    print("The table below summarizes key practices.")
    print()

    rows = [
        ("Stateless design",
         "Each request is independent — no session affinity needed"),
        ("Horizontal scaling",
         "Run multiple replicas behind a load balancer"),
        ("Config as volume",
         "Mount config/ via ConfigMap or volume — update without rebuilding"),
        ("Resource limits",
         "Set CPU/memory requests and limits to prevent noisy neighbors"),
        ("Separate safety model",
         "Offload safety checks to a dedicated model to reduce latency"),
        ("Graceful shutdown",
         "Handle SIGTERM to drain in-flight requests before stopping"),
        ("Centralized logging",
         "Ship structured logs (JSON) to ELK/Loki for rail-activation analysis"),
        ("Rate limiting",
         "Protect the LLM backend from burst traffic with API gateway limits"),
    ]

    practice_width = max(len(r[0]) for r in rows)
    detail_width = max(len(r[1]) for r in rows)

    header = f"{'Practice':<{practice_width}}  {'Details':<{detail_width}}"
    separator = f"{'-' * practice_width}  {'-' * detail_width}"

    print(header)
    print(separator)
    for practice, detail in rows:
        print(f"{practice:<{practice_width}}  {detail}")

    print()
    print("Tip: start with 2-3 replicas and autoscale based on CPU or request")
    print("latency.  NeMo Guardrails is CPU-bound (the LLM backend is the")
    print("bottleneck), so horizontal scaling is straightforward.")


async def main() -> None:
    """Run all sections of the containerized-deployment lesson."""
    print_section("Containerized NeMo Guardrails")

    print("Production AI applications need reproducible, portable deployments.")
    print("Containerizing NeMo Guardrails gives you:")
    print()
    print("  1. Reproducibility — the same image runs in dev, staging, and prod")
    print("  2. Isolation      — dependencies are pinned inside the image")
    print("  3. Scalability    — orchestrators (Kubernetes, OpenShift) can scale")
    print("                      guardrail replicas independently of the LLM")
    print("  4. Observability  — health checks, probes, and structured logs")
    print()
    print("This lesson walks through the key artifacts you need, then verifies")
    print("the guardrails configuration locally before you build the image.")

    # ---- Print container artifacts ----
    show_dockerfile()
    show_docker_compose()
    show_health_checks()

    # ---- Live demo with guardrails ----
    if not await check_ollama():
        print()
        print("Skipping local demo — Ollama is not running.")
        print("The printed artifacts above are still valid.")
    else:
        await run_local_demo()

    # ---- Scaling guidance ----
    show_scaling_considerations()

    print()
    print("=" * 64)
    print("  Lesson complete!")
    print("=" * 64)
    print()
    print("You now have production-ready Dockerfile, docker-compose.yml, and")
    print("Kubernetes probe definitions.  Next up: L2-M2.2 — Guardrails")
    print("Orchestrator, where we integrate with OpenShift AI.")


if __name__ == "__main__":
    asyncio.run(main())
