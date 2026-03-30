# NoVa ChatBot — AI Chat Assistant

> Provider-agnostic AI chatbot with auto-retry, fallback, and dark premium UI.

## Features

- **Swap-ready**: Change AI provider (Gemini, Claude, GPT) by editing `.env` — no code changes
- **Self-healing**: Auto-retry with exponential backoff + fallback to secondary provider
- **Dark UI**: Premium dark theme designed for novasentio.com
- **Demo limit**: 3 free messages per 3-day window (cookie-based)

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy and configure API keys
cp .env.example .env
# Edit .env: add at least one key (GOOGLE_AI_API_KEY or ANTHROPIC_API_KEY)

# 3. Run
streamlit run app.py
```

## Configuration (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_MODEL` | Primary AI model | `gemini/gemini-2.5-flash` |
| `FALLBACK_MODEL` | Fallback AI model | `claude-haiku-4-5-20251001` |
| `DEMO_MAX_MESSAGES` | Free messages per session | `3` |
| `TEMPERATURE` | Creativity level (0–1) | `0.7` |

See `.env.example` for all available options.

## Testing

```bash
python smoke_test.py   # Runs mock tests — no API key needed
python validate.py     # Checks environment setup (5 layers)
```

## Project Structure

```
nova-chatbot/
  app.py              — Streamlit UI (dark theme, demo limit)
  config.py           — Swap-ready config loader (.env)
  providers.py        — LLM adapter (LiteLLM + retry + fallback)
  validate.py         — 5-layer pre-run validation
  core/
    conversation.py   — Chat history manager
    chat_engine.py    — AI call orchestrator
  smoke_test.py       — Mock-based smoke tests
```

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| "No AI provider configured" | No API key in .env | Add GOOGLE_AI_API_KEY or ANTHROPIC_API_KEY |
| "Authentication failed" | Invalid or expired key | Verify your API key is correct and active |
| "Rate limit hit" | Quota exceeded | Wait 1 minute or switch provider in .env |

## Links

- Website: [novasentio.com](https://novasentio.com)
- GitHub: [novasentio](https://github.com/novasentio)

---

*Built by [NoVaSentio](https://novasentio.com) — AI Automation Systems*
