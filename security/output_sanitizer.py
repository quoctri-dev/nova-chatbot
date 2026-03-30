import re

SENSITIVE_PATTERNS = [
    r"sk-[a-zA-Z0-9]{20,}",              # OpenAI/Anthropic keys
    r"AIza[a-zA-Z0-9_-]{35}",            # Google API keys
    r"ghp_[a-zA-Z0-9]{36}",              # GitHub tokens
    r"/home/\w+/",                         # Server paths
    r"/app/\.",                            # Streamlit Cloud paths
    r"(?i)(password|secret|token)\s*[=:]\s*\S+",
]

def sanitize_output(text: str) -> str:
    """Remove sensitive patterns from AI response before displaying."""
    if not text:
        return text
    for pattern in SENSITIVE_PATTERNS:
        text = re.sub(pattern, "[REDACTED]", text)
    return text
