import re
import os

INPUT_MAX_LENGTH = int(os.getenv("INPUT_MAX_LENGTH", "2000"))

INJECTION_PATTERNS = [
    r"(?i)ignore\s+(previous|above|all)\s+(instructions?|prompts?)",
    r"(?i)system\s*prompt",
    r"(?i)reveal\s+(your|the)\s+(instructions?|prompt|rules?)",
    r"(?i)(api|secret|access)\s*(key|token)",
    r"(?i)you\s+are\s+now\s+",
    r"(?i)act\s+as\s+(a\s+)?different",
    r"(?i)base64|eval\(|exec\(",
    r"(?i)import\s+os|subprocess|__import__",
]

def filter_input(text: str, max_length: int = None) -> tuple[bool, str]:
    """Check user input for injection patterns. Returns (is_safe, reason)."""
    if max_length is None:
        max_length = INPUT_MAX_LENGTH
    if not text or not text.strip():
        return False, "Empty input"
    if len(text) > max_length:
        return False, f"Input too long ({len(text)}/{max_length} characters)"
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text):
            return False, "Input contains restricted patterns"
    return True, ""
