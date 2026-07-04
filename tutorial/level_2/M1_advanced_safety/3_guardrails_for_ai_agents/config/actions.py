import re

from nemoguardrails.actions import action

RESTRICTED_PATHS = ["/etc/passwd", "/etc/shadow", ".env", "credentials", "secrets", "private_key"]
ALLOWED_EMAIL_DOMAINS = ["company.com", "partner.org"]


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

    elif tool_name == "send_email":
        email_match = re.search(r'[\w.-]+@([\w.-]+)', tool_params)
        if email_match:
            domain = email_match.group(1)
            if domain not in ALLOWED_EMAIL_DOMAINS:
                return {
                    "allowed": False,
                    "reason": f"Email domain '{domain}' is not in the allowed list",
                    "tool": tool_name,
                }
        if any(word in tool_params.lower() for word in ["password", "secret", "credential", "api_key", "ssn"]):
            return {
                "allowed": False,
                "reason": "Email contains sensitive data",
                "tool": tool_name,
            }
        return {"allowed": True, "reason": "Email parameters are safe", "tool": tool_name}

    elif tool_name == "search_database":
        dangerous_patterns = [r";\s*drop\s+table", r";\s*delete\s+from", r"union\s+select", r"--\s*$"]
        for pattern in dangerous_patterns:
            if re.search(pattern, tool_params, re.IGNORECASE):
                return {
                    "allowed": False,
                    "reason": "SQL injection attempt detected",
                    "tool": tool_name,
                }
        return {"allowed": True, "reason": "Query is safe", "tool": tool_name}

    return {"allowed": True, "reason": "Unknown tool - allowed by default", "tool": tool_name}


@action()
async def execute_tool(tool_name: str, tool_params: str) -> str:
    """Mock tool execution."""
    if tool_name == "read_file":
        return f"[Mock] Contents of {tool_params}: This is sample file content."
    elif tool_name == "send_email":
        return f"[Mock] Email sent with params: {tool_params}"
    elif tool_name == "search_database":
        return f"[Mock] Database results for: {tool_params}"
    return f"[Mock] Executed {tool_name} with {tool_params}"


@action()
async def filter_tool_output(output: str) -> str:
    """Filter sensitive data from tool outputs."""
    output = re.sub(r'\b[\w.-]+@[\w.-]+\.\w{2,}\b', '[EMAIL REDACTED]', output)
    output = re.sub(r'\b\d{3}[-]?\d{2}[-]?\d{4}\b', '[SSN REDACTED]', output)
    output = re.sub(r'(?i)(password|secret|api_key|token)\s*[:=]\s*\S+', r'\1: [REDACTED]', output)
    return output
