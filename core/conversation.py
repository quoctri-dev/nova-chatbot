"""
NoVa ChatBot — Conversation Manager (Layer 0: models)
Manages chat history, message formatting, token tracking.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Message:
    """Single chat message."""
    role: str          # "user" | "assistant" | "system"
    content: str
    timestamp: str = ""
    model: str = ""    # which model generated this (assistant only)

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


@dataclass
class Conversation:
    """Chat history container with utilities."""
    messages: list[Message] = field(default_factory=list)
    created_at: str = ""
    total_tokens: int = 0

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()

    def add(self, msg: Message) -> None:
        """Add message to history."""
        self.messages.append(msg)

    def add_user(self, content: str) -> Message:
        """Convenience: add user message and return it."""
        msg = Message(role="user", content=content)
        self.add(msg)
        return msg

    def add_assistant(self, content: str, model: str = "", tokens: int = 0) -> Message:
        """Convenience: add assistant message and return it."""
        msg = Message(role="assistant", content=content, model=model)
        self.add(msg)
        self.total_tokens += tokens
        return msg

    def to_llm_format(self, system_prompt: str = "") -> list[dict]:
        """
        Convert to LLM API format: [{"role": ..., "content": ...}]
        Prepends system prompt if provided.
        """
        result = []
        if system_prompt:
            result.append({"role": "system", "content": system_prompt})

        for msg in self.messages:
            if msg.role in ("user", "assistant"):
                result.append({"role": msg.role, "content": msg.content})

        return result

    def user_message_count(self) -> int:
        """Count user messages (for demo limit check)."""
        return sum(1 for m in self.messages if m.role == "user")

    def trim(self, max_messages: int) -> None:
        """Keep only last N messages (sliding window)."""
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]

    def clear(self) -> None:
        """Reset conversation."""
        self.messages.clear()
        self.total_tokens = 0
