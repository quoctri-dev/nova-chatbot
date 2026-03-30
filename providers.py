"""
NoVa ChatBot — AI Provider Layer (swap-ready)
LiteLLM abstraction + retry + fallback + structured logging.
Pattern: LeadScore providers.py adapted for chat.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass

from loguru import logger

from config import Config


# --- Response Model ---
@dataclass
class AIResponse:
    """Normalized response from any LLM provider."""
    content: str
    model: str
    tokens_used: int = 0
    duration_ms: int = 0
    fallback_used: bool = False


# --- Error Classification (what/why/fix) ---
class AIProviderError(Exception):
    """Self-healing error with diagnosis."""
    def __init__(self, what: str, why: str, fix: str):
        self.what = what
        self.why = why
        self.fix = fix
        super().__init__(f"{what} — {why} — Fix: {fix}")


# --- Diagnose Errors ---
def _diagnose_error(e: Exception, model: str) -> AIProviderError:
    """Classify error and suggest fix (SH1-SH2)."""
    err_str = str(e).lower()

    if "authentication" in err_str or "api key" in err_str or "401" in err_str:
        return AIProviderError(
            what=f"Authentication failed for {model}",
            why="API key is invalid or expired",
            fix="Check your API key in .env — ensure it's correct and active"
        )
    elif "rate" in err_str or "429" in err_str or "quota" in err_str:
        return AIProviderError(
            what=f"Rate limit hit for {model}",
            why="Too many requests or quota exceeded",
            fix="Wait a moment and retry, or switch to fallback provider"
        )
    elif "timeout" in err_str or "timed out" in err_str:
        return AIProviderError(
            what=f"Request timed out for {model}",
            why="Server took too long to respond",
            fix="Check internet connection, or try again"
        )
    elif "connection" in err_str or "network" in err_str:
        return AIProviderError(
            what=f"Connection failed for {model}",
            why="Cannot reach the API server",
            fix="Check internet connection and firewall settings"
        )
    else:
        return AIProviderError(
            what=f"Unexpected error with {model}",
            why=str(e)[:200],
            fix="Check logs for details, or switch provider in .env"
        )


# --- Core LLM Call ---
def call_llm(
    messages: list[dict],
    config: Config,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> AIResponse:
    """
    Call LLM with retry + fallback.
    messages: [{"role": "system"|"user"|"assistant", "content": "..."}]
    Returns AIResponse or raises AIProviderError.
    """
    from litellm import completion  # Lazy import (SH — only fail if actually called)

    temperature = temperature if temperature is not None else config.temperature
    max_tokens = max_tokens if max_tokens is not None else config.max_tokens

    # Build provider chain: primary → fallback
    providers = []
    if config.has_primary_key:
        providers.append((config.llm_model, config.llm_api_key, config.llm_model))
    if config.has_fallback_key:
        providers.append((config.fallback_model, config.fallback_api_key, config.fallback_model))

    if not providers:
        raise AIProviderError(
            what="No AI provider configured",
            why="Neither primary nor fallback API key found in .env",
            fix="Set GOOGLE_AI_API_KEY or ANTHROPIC_API_KEY in your .env file"
        )

    last_error = None

    for idx, (model, api_key, model_name) in enumerate(providers):
        is_fallback = idx > 0

        # Set API key for LiteLLM
        _set_api_key(model, api_key)

        # Retry loop per provider (SH4: max 3, exponential backoff)
        for attempt in range(1, config.max_retries + 1):
            start_ms = time.time()
            try:
                logger.bind(service="llm", model=model_name, attempt=attempt).info(
                    f"Calling LLM {'(fallback)' if is_fallback else '(primary)'}"
                )

                response = completion(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    api_key=api_key,
                )

                duration = int((time.time() - start_ms) * 1000)
                content = response.choices[0].message.content or ""
                tokens = getattr(response.usage, "total_tokens", 0) if response.usage else 0

                logger.bind(
                    service="llm", model=model_name,
                    duration_ms=duration, tokens=tokens, status="ok"
                ).info("LLM response received")

                return AIResponse(
                    content=content,
                    model=model_name,
                    tokens_used=tokens,
                    duration_ms=duration,
                    fallback_used=is_fallback,
                )

            except Exception as e:
                duration = int((time.time() - start_ms) * 1000)
                last_error = _diagnose_error(e, model_name)

                logger.bind(
                    service="llm", model=model_name,
                    attempt=attempt, duration_ms=duration, status="error"
                ).warning(f"LLM call failed: {last_error.what}")

                if attempt < config.max_retries:
                    wait = config.retry_backoff * (2 ** (attempt - 1))
                    logger.info(f"Retrying in {wait:.1f}s...")
                    time.sleep(wait)

        # All retries exhausted for this provider
        if is_fallback or len(providers) == 1:
            break
        logger.warning(f"Primary provider exhausted, switching to fallback...")

    # All providers failed
    raise last_error or AIProviderError(
        what="All AI providers failed",
        why="Both primary and fallback exhausted retries",
        fix="Check API keys and internet connection"
    )


def _set_api_key(model: str, api_key: str):
    """Set env var that LiteLLM expects for the given model."""
    if "gemini" in model.lower():
        os.environ["GEMINI_API_KEY"] = api_key
    elif "claude" in model.lower() or "anthropic" in model.lower():
        os.environ["ANTHROPIC_API_KEY"] = api_key
    elif "gpt" in model.lower() or "openai" in model.lower():
        os.environ["OPENAI_API_KEY"] = api_key
