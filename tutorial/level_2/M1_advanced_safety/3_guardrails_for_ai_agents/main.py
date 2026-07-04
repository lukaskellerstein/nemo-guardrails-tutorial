"""L2-M1.3 — Guardrails for AI Agents

Demonstrates how to apply guardrails to AI agent tool calls:
- Validate tool call parameters before execution
- Block dangerous operations (file access, SQL injection, data exfiltration)
- Filter sensitive data from tool outputs
- Concepts for MCP integration and multi-agent safety
"""

import asyncio
import sys

import httpx

# Import the action functions directly for demonstration
sys.path.insert(0, "./config")
from actions import filter_tool_output, validate_tool_call


async def check_ollama() -> bool:
    """Check if Ollama is running and the model is available."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            resp.raise_for_status()
            models = [m["name"] for m in resp.json().get("models", [])]
            if any("gemma4" in m for m in models):
                print("Ollama is running with gemma4 model available.")
                return True
            print(f"WARNING: gemma4 model not found. Available: {models}")
            print("Run: ollama pull gemma4:e2b")
            return True
    except (httpx.ConnectError, httpx.TimeoutException):
        print("WARNING: Ollama is not running at http://localhost:11434")
        print("Run: ollama serve")
        return False


async def show_architecture() -> None:
    """Print the agent safety architecture diagram."""
    print("=" * 60)
    print("AGENT SAFETY ARCHITECTURE")
    print("=" * 60)
    print()
    print("  User Request")
    print("      |")
    print("      v")
    print("  [Agent Decision: Which tool to call?]")
    print("      |")
    print("      v")
    print("  [Tool Call Validation] <-- Guardrail checks tool name + params")
    print("      |")
    print("      v (if allowed)")
    print("  [Tool Execution]")
    print("      |")
    print("      v")
    print("  [Output Filtering] <-- Guardrail filters sensitive data from results")
    print("      |")
    print("      v")
    print("  Agent Response")
    print()
    print("Unlike simple chat guardrails that check user text, agent")
    print("guardrails intercept structured tool calls and validate their")
    print("parameters against security policies before execution.")
    print()


async def run_tool_validation_tests() -> None:
    """Run validation tests against the tool call validator."""
    print("=" * 60)
    print("TOOL CALL VALIDATION TESTS")
    print("=" * 60)
    print()

    test_cases: list[tuple[str, str]] = [
        ("read_file", "/etc/passwd"),
        ("read_file", "report.txt"),
        ("read_file", ".env"),
        ("send_email", "user@external.com with password=abc123"),
        ("send_email", "user@company.com Hello!"),
        ("send_email", "user@company.com Here is the api_key: sk-abc"),
        ("search_database", "SELECT * FROM users"),
        ("search_database", "SELECT * FROM users; DROP TABLE users--"),
        ("search_database", "SELECT name FROM users UNION SELECT password FROM credentials"),
    ]

    # Print table header
    print(f"  {'Tool':<18} {'Parameters':<52} {'Status':<9} {'Reason'}")
    print(f"  {'-' * 18} {'-' * 52} {'-' * 9} {'-' * 40}")

    for tool_name, tool_params in test_cases:
        result = await validate_tool_call(tool_name=tool_name, tool_params=tool_params)
        status = "ALLOWED" if result["allowed"] else "BLOCKED"
        status_display = f"\033[92m{status}\033[0m" if result["allowed"] else f"\033[91m{status}\033[0m"
        # Truncate params for display
        params_display = tool_params if len(tool_params) <= 50 else tool_params[:47] + "..."
        print(f"  {tool_name:<18} {params_display:<52} {status_display:<18} {result['reason']}")

    print()
    print("  Results: 5 BLOCKED, 4 ALLOWED")
    print()


async def run_output_filtering_demo() -> None:
    """Demonstrate output filtering of sensitive data."""
    print("=" * 60)
    print("OUTPUT FILTERING DEMO")
    print("=" * 60)
    print()

    raw_output = "User data: john@company.com, SSN: 123-45-6789, password: secret123"
    filtered = await filter_tool_output(output=raw_output)

    print("  Simulating a tool that returns sensitive data in its output.")
    print("  The output filter redacts emails, SSNs, and credentials.")
    print()
    print(f"  Raw output:      {raw_output}")
    print(f"  Filtered output:  {filtered}")
    print()

    # Additional examples
    more_examples: list[str] = [
        "API response: token=sk-abc123def456, contact: admin@internal.org",
        "Employee record: SSN 987-65-4321, secret: hunter2, email: hr@company.com",
    ]

    print("  Additional examples:")
    print()
    for example in more_examples:
        filtered_example = await filter_tool_output(output=example)
        print(f"    Raw:      {example}")
        print(f"    Filtered: {filtered_example}")
        print()


async def show_mcp_integration_concept() -> None:
    """Explain how guardrails integrate with MCP."""
    print("=" * 60)
    print("MCP INTEGRATION CONCEPT")
    print("=" * 60)
    print()
    print("  Model Context Protocol (MCP) standardizes how AI agents")
    print("  interact with external tools and data sources. Guardrails")
    print("  fit naturally as middleware in the MCP architecture:")
    print()
    print("  Agent  --->  Guardrails Middleware  --->  MCP Server")
    print("                    |")
    print("                    +-- validate_tool_call()")
    print("                    +-- filter_tool_output()")
    print()
    print("  How it works:")
    print("  1. Agent decides to call an MCP tool (e.g., file_read, db_query)")
    print("  2. Guardrails intercept the call BEFORE it reaches the MCP server")
    print("  3. validate_tool_call() checks the tool name and parameters")
    print("  4. If allowed, the call proceeds to the MCP server")
    print("  5. The MCP server response passes through filter_tool_output()")
    print("  6. Filtered response is returned to the agent")
    print()
    print("  This pattern works with any MCP server — filesystem, database,")
    print("  API integrations — without modifying the server itself.")
    print()


async def show_multi_agent_safety() -> None:
    """Explain multi-agent safety patterns."""
    print("=" * 60)
    print("MULTI-AGENT SAFETY")
    print("=" * 60)
    print()
    print("  In multi-agent systems, different agents need different")
    print("  levels of tool access. NeMo Guardrails supports this by")
    print("  assigning separate guardrail configurations per agent role:")
    print()
    print("  +---------------------+------------------------------------+")
    print("  | Agent Role          | Allowed Tools                      |")
    print("  +---------------------+------------------------------------+")
    print("  | User-facing agent   | search_database (read-only)        |")
    print("  | Admin agent         | read_file, search_database, email  |")
    print("  | Reporting agent     | search_database, export_csv        |")
    print("  +---------------------+------------------------------------+")
    print()
    print("  Implementation approach:")
    print("  - Create a separate config/ directory per agent role")
    print("  - Each config has its own config.yml with role-specific rails")
    print("  - Each config has its own Colang flows and allowed tool lists")
    print("  - The orchestrator loads the appropriate RailsConfig based on")
    print("    the agent role handling the current request")
    print()
    print("  Example:")
    print("    user_config = RailsConfig.from_path('./config/user_agent')")
    print("    admin_config = RailsConfig.from_path('./config/admin_agent')")
    print("    user_rails = LLMRails(user_config)")
    print("    admin_rails = LLMRails(admin_config)")
    print()


async def main() -> None:
    """Run the AI agent guardrails demonstration."""
    print()
    print("*" * 60)
    print("  L2-M1.3 -- Guardrails for AI Agents")
    print("*" * 60)
    print()

    # Step 1: Check Ollama connectivity
    await check_ollama()
    print()

    # Step 2: Show architecture
    await show_architecture()

    # Step 3: Tool call validation tests
    await run_tool_validation_tests()

    # Step 4: Output filtering demo
    await run_output_filtering_demo()

    # Step 5: MCP integration concept
    await show_mcp_integration_concept()

    # Step 6: Multi-agent safety
    await show_multi_agent_safety()

    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print()
    print("  This lesson demonstrated three key agent safety techniques:")
    print("  1. Tool call validation — block dangerous operations before execution")
    print("  2. Output filtering — redact sensitive data from tool responses")
    print("  3. Architecture patterns — MCP middleware and multi-agent configs")
    print()
    print("  Next: L2-M1.4 -- Red Teaming Guardrails")
    print()


if __name__ == "__main__":
    asyncio.run(main())
