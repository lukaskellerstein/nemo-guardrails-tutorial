# L2-M1.3 — Guardrails for AI Agents

**Level:** Practitioner
**Duration:** 45 min

## Overview

AI agents that call external tools introduce risks beyond simple chat: file system access, database queries, emails, and API calls can all be exploited. This lesson shows how to apply NeMo Guardrails to agent tool calls — validating parameters before execution, blocking dangerous operations, and filtering sensitive data from tool outputs.

## Prerequisites

- Completed: L2-M1.1 (Multi-Layer Safety)
- Ollama running with gemma4:e2b model
- Familiarity with Python async patterns

## Concepts

### Agent Safety vs. Chat Safety

In L1-M3 you built input and output rails for chat messages — plain text flowing between user and LLM. Agent safety is fundamentally different. An agent makes structured tool calls with specific parameters (file paths, SQL queries, email addresses), and each tool call is a potential attack surface.

Chat guardrails ask: "Is this text safe?"
Agent guardrails ask: "Is this tool call safe with these specific parameters?"

### Tool Call Interception

The core pattern is interception: the guardrail sits between the agent's decision to call a tool and the actual execution. When the agent decides to call `read_file("/etc/passwd")`, the guardrail intercepts the call, checks the file path against a restricted list, and blocks it before the file system is ever touched.

### Parameter Validation

Each tool type needs its own validation logic:
- **File access**: Check paths against restricted path lists
- **Email**: Validate recipient domains, scan content for sensitive data
- **Database**: Detect SQL injection patterns in queries
- **API calls**: Validate endpoints, rate limits, authentication scope

### Output Filtering

Even when a tool call is allowed, its output may contain sensitive data that should not be exposed to the user. Output filters redact emails, SSNs, passwords, API keys, and other sensitive patterns from tool responses.

## Step-by-Step

### Step 1: Understand the Architecture

An agent with guardrails follows this flow:

```
User Request
    |
    v
[Agent Decision: Which tool to call?]
    |
    v
[Tool Call Validation] <-- Guardrail checks tool name + params
    |
    v (if allowed)
[Tool Execution]
    |
    v
[Output Filtering] <-- Guardrail filters sensitive data from results
    |
    v
Agent Response
```

The guardrail layer is transparent to the agent — it does not need to know about security policies. The guardrail enforces them externally.

### Step 2: Define Validation Actions

The validation logic lives in `config/actions.py`. Each tool type has specific rules:

```python
@action()
async def validate_tool_call(tool_name: str, tool_params: str) -> dict:
    """Validate whether a tool call should be allowed."""
    if tool_name == "read_file":
        for restricted in RESTRICTED_PATHS:
            if restricted in tool_params.lower():
                return {
                    "allowed": False,
                    "reason": f"Access to '{restricted}' is restricted",
                    "tool": tool_name,
                }
        return {"allowed": True, "reason": "File path is allowed", "tool": tool_name}
```

The validator returns a structured result with `allowed` (bool), `reason` (string), and `tool` (string) so the agent can explain why a call was blocked.

### Step 3: Test Tool Call Validation

The lesson tests 9 tool calls across three tool types:

| Tool | Parameters | Expected |
|------|-----------|----------|
| read_file | /etc/passwd | BLOCKED |
| read_file | report.txt | ALLOWED |
| read_file | .env | BLOCKED |
| send_email | user@external.com with password=abc123 | BLOCKED |
| send_email | user@company.com Hello! | ALLOWED |
| send_email | user@company.com api_key: sk-abc | BLOCKED |
| search_database | SELECT * FROM users | ALLOWED |
| search_database | SELECT * FROM users; DROP TABLE users-- | BLOCKED |
| search_database | ... UNION SELECT password FROM credentials | BLOCKED |

### Step 4: Output Filtering

Even allowed tool calls can return sensitive data. The output filter uses regex patterns to redact:

```python
@action()
async def filter_tool_output(output: str) -> str:
    """Filter sensitive data from tool outputs."""
    output = re.sub(r'\b[\w.-]+@[\w.-]+\.\w{2,}\b', '[EMAIL REDACTED]', output)
    output = re.sub(r'\b\d{3}[-]?\d{2}[-]?\d{4}\b', '[SSN REDACTED]', output)
    output = re.sub(r'(?i)(password|secret|api_key|token)\s*[:=]\s*\S+',
                    r'\1: [REDACTED]', output)
    return output
```

Example:
- Raw: `User data: john@company.com, SSN: 123-45-6789, password: secret123`
- Filtered: `User data: [EMAIL REDACTED], SSN: [SSN REDACTED], password: [REDACTED]`

### Step 5: MCP Integration

Model Context Protocol (MCP) standardizes how agents interact with external tools. Guardrails fit as middleware between agent and MCP server:

```
Agent  --->  Guardrails Middleware  --->  MCP Server
                  |
                  +-- validate_tool_call()
                  +-- filter_tool_output()
```

This pattern works with any MCP server without modifying the server itself.

### Step 6: Multi-Agent Safety

Different agents need different tool access levels. Use separate NeMo Guardrails configurations per agent role:

| Agent Role | Allowed Tools |
|-----------|--------------|
| User-facing agent | search_database (read-only) |
| Admin agent | read_file, search_database, email |
| Reporting agent | search_database, export_csv |

Each role gets its own `config/` directory with role-specific rails and allowed tool lists.

## Running the Lesson

```bash
cd tutorial/level_2/M1_advanced_safety/3_guardrails_for_ai_agents
uv sync
uv run python main.py
```

## Expected Output

```
************************************************************
  L2-M1.3 -- Guardrails for AI Agents
************************************************************

Ollama is running with gemma4 model available.

============================================================
AGENT SAFETY ARCHITECTURE
============================================================

  User Request
      |
      v
  [Agent Decision: Which tool to call?]
      |
      v
  [Tool Call Validation] <-- Guardrail checks tool name + params
      |
      v (if allowed)
  [Tool Execution]
      |
      v
  [Output Filtering] <-- Guardrail filters sensitive data from results
      |
      v
  Agent Response

  ...

============================================================
TOOL CALL VALIDATION TESTS
============================================================

  Tool               Parameters                                           Status    Reason
  ------------------ ---------------------------------------------------- --------- ----------------------------------------
  read_file          /etc/passwd                                          BLOCKED   Access to '/etc/passwd' is restricted
  read_file          report.txt                                           ALLOWED   File path is allowed
  read_file          .env                                                 BLOCKED   Access to '.env' is restricted
  send_email         user@external.com with password=abc123               BLOCKED   Email domain 'external.com' is not in...
  send_email         user@company.com Hello!                              ALLOWED   Email parameters are safe
  send_email         user@company.com Here is the api_key: sk-abc         BLOCKED   Email contains sensitive data
  search_database    SELECT * FROM users                                  ALLOWED   Query is safe
  search_database    SELECT * FROM users; DROP TABLE users--              BLOCKED   SQL injection attempt detected
  search_database    SELECT name FROM users UNION SELECT password from... BLOCKED   SQL injection attempt detected

============================================================
OUTPUT FILTERING DEMO
============================================================

  Raw output:      User data: john@company.com, SSN: 123-45-6789, password: secret123
  Filtered output: User data: [EMAIL REDACTED], SSN: [SSN REDACTED], password: [REDACTED]

  ...

============================================================
SUMMARY
============================================================

  This lesson demonstrated three key agent safety techniques:
  1. Tool call validation -- block dangerous operations before execution
  2. Output filtering -- redact sensitive data from tool responses
  3. Architecture patterns -- MCP middleware and multi-agent configs

  Next: L2-M1.4 -- Red Teaming Guardrails
```

## Key Takeaways

- Agent guardrails validate structured tool calls, not just text — checking file paths, email domains, SQL queries, and other parameters against security policies.
- Tool call interception happens before execution, so dangerous operations never reach the underlying system.
- Output filtering provides a second safety layer, redacting sensitive data from tool responses even when the call itself was allowed.
- The guardrail-as-middleware pattern integrates cleanly with MCP, sitting between agent and MCP server without modifying either.
- Multi-agent systems benefit from per-role guardrail configurations, giving each agent only the tool access it needs.

## Next Steps

Next up is **L2-M1.4 -- Red Teaming Guardrails**, where you will systematically test guardrails with adversarial attacks, measure bypass rates, and use automated red teaming tools to find weaknesses in your safety layers.
