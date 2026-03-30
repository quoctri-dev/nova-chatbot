"""
NoVa ChatBot — Chat Engine (Layer 1: core business logic)
Orchestrates: format conversation → call provider → parse response → update history.
Does NOT know about UI (Streamlit) or specific providers (LiteLLM).
"""

from dataclasses import dataclass

from loguru import logger

from config import Config
from providers import AIResponse, AIProviderError, call_llm
from .conversation import Conversation


@dataclass
class ChatResult:
    """Result of a chat turn."""
    content: str
    model: str
    tokens_used: int = 0
    duration_ms: int = 0
    fallback_used: bool = False
    error: str = ""        # empty = success
    error_fix: str = ""    # suggestion for user


class ChatEngine:
    """
    Stateless chat orchestrator.
    Receives conversation + user input → returns ChatResult.
    """

    def __init__(self, config: Config):
        self.config = config

    def chat(self, conversation: Conversation, user_input: str) -> ChatResult:
        """
        Process one chat turn:
        1. Add user message to conversation
        2. Trim if too long
        3. Format for LLM
        4. Call provider (retry + fallback handled by providers.py)
        5. Add assistant response to conversation
        6. Return result
        """
        # 1. Add user message
        conversation.add_user(user_input)

        # 2. Trim conversation to max length
        conversation.trim(self.config.max_conversation_messages)

        # 3. Format for LLM API
        messages = conversation.to_llm_format(
            system_prompt=self.config.system_prompt
        )

        # 4. Call provider
        try:
            logger.bind(service="chat_engine").info(
                f"Processing chat turn (history: {len(conversation.messages)} msgs)"
            )

            response: AIResponse = call_llm(
                messages=messages,
                config=self.config,
            )

            # 5. Add assistant response
            conversation.add_assistant(
                content=response.content,
                model=response.model,
                tokens=response.tokens_used,
            )

            return ChatResult(
                content=response.content,
                model=response.model,
                tokens_used=response.tokens_used,
                duration_ms=response.duration_ms,
                fallback_used=response.fallback_used,
            )

        except AIProviderError as e:
            logger.bind(service="chat_engine").error(f"Chat failed: {e.what}")

            # Remove the user message we just added (failed turn)
            if conversation.messages and conversation.messages[-1].role == "user":
                conversation.messages.pop()

            return ChatResult(
                content="",
                model="",
                error=e.what,
                error_fix=e.fix,
            )

        except Exception as e:
            logger.bind(service="chat_engine").error(f"Unexpected error: {e}")

            if conversation.messages and conversation.messages[-1].role == "user":
                conversation.messages.pop()

            return ChatResult(
                content="",
                model="",
                error=f"Unexpected error: {str(e)[:200]}",
                error_fix="Try again or check the logs for details.",
            )
