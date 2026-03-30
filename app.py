"""
NoVa ChatBot — Streamlit App (Layer 4: wiring)
Dark theme matching novasentio.com v19.1. Demo cookie limit.
"""

import sys
import time
from pathlib import Path

import streamlit as st

# --- Add project root to path ---
sys.path.insert(0, str(Path(__file__).parent))

from config import get_config
from validate import validate_full_setup
from core.conversation import Conversation
from core.chat_engine import ChatEngine
from security import check_rate_limit, filter_input, sanitize_output

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="NoVa ChatBot — AI Assistant",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ============================================================
# CUSTOM CSS — Dark theme matching novasentio.com
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@500;600;700&display=swap');

/* === Base === */
html, body, [class*="css"] {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #06060a 0%, #0a0a14 50%, #06060a 100%);
}
header[data-testid="stHeader"] {
    background: rgba(6,6,10,0.8);
    backdrop-filter: blur(10px);
}

/* === Hide Streamlit defaults === */
#MainMenu, footer, .stDeployButton { display: none !important; }

/* === Chat messages === */
div[data-testid="stChatMessage"] {
    background: rgba(18,18,26,0.6);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 12px;
    backdrop-filter: blur(8px);
}
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: rgba(26,26,46,0.7);
    border-color: rgba(66,215,245,0.15);
}
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: rgba(12,12,20,0.8);
    border-left: 3px solid #42d7f5;
}

/* === Chat input === */
div[data-testid="stChatInput"] {
    background: rgba(18,18,26,0.8);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
}
div[data-testid="stChatInput"]:focus-within {
    border-color: #42d7f5;
    box-shadow: 0 0 0 2px rgba(66,215,245,0.15);
}
div[data-testid="stChatInput"] textarea {
    color: #f0f0f0 !important;
    font-family: 'Inter', sans-serif !important;
}

/* === Sidebar === */
section[data-testid="stSidebar"] {
    background: #0a0a0f;
    border-right: 1px solid rgba(255,255,255,0.06);
}

/* === Typography === */
h1, h2, h3 { font-family: 'Outfit', sans-serif !important; color: #f0f0f0 !important; }
p, li, span { color: #e0e0e0; }
a { color: #42d7f5; }

/* === Custom header === */
.nova-header {
    text-align: center;
    padding: 32px 0 16px;
}
.nova-header h1 {
    font-family: 'Outfit', sans-serif !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
    background: linear-gradient(135deg, #42d7f5, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -0.02em;
}
.nova-header p {
    color: #a0a0a0;
    font-size: 0.95rem;
    margin-top: 4px;
}

/* === Demo limit banner === */
.demo-banner {
    background: rgba(66,215,245,0.08);
    border: 1px solid rgba(66,215,245,0.2);
    border-radius: 12px;
    padding: 16px 20px;
    text-align: center;
    margin: 8px 0 16px;
}
.demo-banner .count {
    font-size: 1.5rem;
    font-weight: 700;
    color: #42d7f5;
}
.demo-banner p {
    color: #a0a0a0;
    font-size: 0.85rem;
    margin: 4px 0 0;
}

/* === Limit reached === */
.limit-card {
    background: linear-gradient(135deg, rgba(66,215,245,0.08), rgba(167,139,250,0.08));
    border: 1px solid rgba(66,215,245,0.2);
    border-radius: 16px;
    padding: 32px;
    text-align: center;
    margin: 24px 0;
}
.limit-card h3 {
    color: #42d7f5 !important;
    font-size: 1.25rem !important;
    margin-bottom: 8px;
}
.limit-card p { color: #a0a0a0; font-size: 0.9rem; }
.limit-card a {
    display: inline-block;
    margin-top: 16px;
    padding: 10px 28px;
    background: linear-gradient(135deg, #42d7f5, #2eb8d4);
    color: #06060a !important;
    font-weight: 600;
    border-radius: 8px;
    text-decoration: none;
    transition: transform 0.15s ease;
}
.limit-card a:hover { transform: translateY(-1px); }

/* === Error card === */
.error-card {
    background: rgba(244,63,94,0.08);
    border: 1px solid rgba(244,63,94,0.2);
    border-radius: 12px;
    padding: 16px 20px;
    margin: 8px 0;
}
.error-card h4 { color: #f43f5e !important; margin: 0 0 4px; font-size: 0.95rem; }
.error-card p { color: #a0a0a0; font-size: 0.85rem; margin: 2px 0; }

/* === Typing indicator === */
@keyframes blink {
    0%, 100% { opacity: 0.3; }
    50% { opacity: 1; }
}
.typing-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #42d7f5;
    margin: 0 2px;
    animation: blink 1.4s infinite;
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }

/* === Model badge === */
.model-badge {
    display: inline-block;
    font-size: 0.7rem;
    color: #666;
    padding: 2px 8px;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 4px;
    margin-top: 4px;
}

/* === Welcome section === */
.welcome-section {
    text-align: center;
    padding: 48px 20px 32px;
    max-width: 600px;
    margin: 0 auto;
}
.welcome-icon {
    font-size: 3rem;
    margin-bottom: 12px;
}
.welcome-section h2 {
    font-family: 'Outfit', sans-serif !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    color: #f0f0f0 !important;
    margin: 0 0 8px;
}
.welcome-section .welcome-sub {
    color: #888;
    font-size: 0.95rem;
    margin: 0 0 32px;
    line-height: 1.5;
}

/* === Suggestion chips === */
.suggestions-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    max-width: 520px;
    margin: 0 auto;
}
.suggestion-chip {
    background: rgba(18,18,26,0.7);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 14px 16px;
    text-align: left;
    cursor: pointer;
    transition: all 0.2s ease;
    text-decoration: none !important;
}
.suggestion-chip:hover {
    border-color: rgba(66,215,245,0.3);
    background: rgba(66,215,245,0.06);
    transform: translateY(-1px);
}
.suggestion-chip .chip-icon {
    font-size: 1.1rem;
    margin-bottom: 6px;
    display: block;
}
.suggestion-chip .chip-text {
    color: #e0e0e0;
    font-size: 0.85rem;
    line-height: 1.4;
    display: block;
}

/* === Capability pills === */
.capabilities {
    display: flex;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 28px;
}
.cap-pill {
    background: rgba(66,215,245,0.06);
    border: 1px solid rgba(66,215,245,0.12);
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 0.78rem;
    color: #42d7f5;
}

/* === Suggestion buttons (Streamlit native) === */
div[data-testid="stButton"] > button[kind="secondary"] {
    background: rgba(18,18,26,0.7) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
    text-align: left !important;
    color: #e0e0e0 !important;
    font-size: 0.85rem !important;
    font-family: 'Inter', sans-serif !important;
    line-height: 1.4 !important;
    min-height: 60px !important;
    white-space: normal !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stButton"] > button[kind="secondary"]:hover {
    border-color: rgba(66,215,245,0.3) !important;
    background: rgba(66,215,245,0.06) !important;
    color: #f0f0f0 !important;
    transform: translateY(-1px);
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DEMO LIMIT (cookie-based via JS)
# ============================================================
DEMO_COOKIE_JS = """
<script>
function getCookie(name) {
    const v = document.cookie.match('(^|;)\\\\s*' + name + '\\\\s*=\\\\s*([^;]+)');
    return v ? v.pop() : '';
}
function setCookie(name, value, days) {
    const d = new Date();
    d.setTime(d.getTime() + days*24*60*60*1000);
    document.cookie = name + '=' + value + ';expires=' + d.toUTCString() + ';path=/;SameSite=Lax';
}

// Init or read demo state
const state = getCookie('nova_chatbot_demo');
if (!state) {
    setCookie('nova_chatbot_demo', JSON.stringify({count: 0, started: Date.now()}), %DAYS%);
}

// Expose to Streamlit
const parsed = JSON.parse(getCookie('nova_chatbot_demo') || '{"count":0,"started":0}');
window.novaChatDemo = parsed;

// Update count function
window.incrementNovaChat = function() {
    parsed.count += 1;
    setCookie('nova_chatbot_demo', JSON.stringify(parsed), %DAYS%);
}

// Check cooldown
window.isNovaChatLimited = function() {
    const elapsed = Date.now() - parsed.started;
    const cooldownMs = %DAYS% * 24 * 60 * 60 * 1000;
    if (parsed.count >= %MAX% && elapsed < cooldownMs) return true;
    if (elapsed >= cooldownMs) {
        // Reset
        setCookie('nova_chatbot_demo', JSON.stringify({count: 0, started: Date.now()}), %DAYS%);
        parsed.count = 0;
        parsed.started = Date.now();
    }
    return false;
}
</script>
"""


# ============================================================
# INIT STATE
# ============================================================
def _model_label(model: str) -> str:
    """Friendly display name for a model string."""
    m = model.lower()
    if "gemini" in m:
        return "⚡ Gemini"
    elif "claude" in m:
        return "🟣 Claude"
    elif "gpt" in m:
        return "🟢 GPT"
    return model


def init_session():
    """Initialize session state."""
    if "config" not in st.session_state:
        st.session_state.config = get_config()

    if "conversation" not in st.session_state:
        st.session_state.conversation = Conversation()

    if "engine" not in st.session_state:
        st.session_state.engine = ChatEngine(st.session_state.config)

    if "msg_count" not in st.session_state:
        st.session_state.msg_count = 0

    # Store available models for swap selector
    if "available_models" not in st.session_state:
        config = st.session_state.config
        models = {}
        if config.has_primary_key:
            models[config.llm_model] = config.llm_api_key
        if config.has_fallback_key:
            models[config.fallback_model] = config.fallback_api_key
        st.session_state.available_models = models

    if "validated" not in st.session_state:
        errors = validate_full_setup()
        st.session_state.validated = errors
        if errors:
            st.session_state.validation_errors = errors


# ============================================================
# MAIN APP
# ============================================================
def main():
    init_session()
    config = st.session_state.config

    # Inject demo cookie JS
    cookie_js = DEMO_COOKIE_JS.replace("%DAYS%", str(config.demo_cooldown_days)).replace(
        "%MAX%", str(config.demo_max_messages)
    )
    st.components.v1.html(cookie_js, height=0)

    # --- Validation errors ---
    if st.session_state.get("validation_errors"):
        st.error("⚠️ Setup issues detected:")
        for err in st.session_state.validation_errors:
            st.markdown(f"- {err}")
        st.stop()

    # --- Header ---
    st.markdown("""
    <div class="nova-header">
        <h1>💬 NoVa ChatBot</h1>
        <p>Your AI assistant — ask anything, get answers instantly</p>
    </div>
    """, unsafe_allow_html=True)

    # --- Demo limit info ---
    remaining = max(0, config.demo_max_messages - st.session_state.msg_count)

    if remaining > 0:
        st.markdown(f"""
        <div class="demo-banner">
            <span class="count">{remaining}</span>
            <p>free messages remaining • Resets every {config.demo_cooldown_days} days</p>
        </div>
        """, unsafe_allow_html=True)

    # --- Sidebar ---
    with st.sidebar:
        st.markdown("### About")
        st.markdown(
            "**NoVa ChatBot** is an AI assistant built by "
            "[NoVaSentio](https://novasentio.com) — "
            "AI solutions for businesses."
        )
        st.markdown("---")
        st.markdown("#### What I can do")
        st.markdown(
            "- ✍️ Write emails, reports & content\n"
            "- 🌐 Translate between languages\n"
            "- 💡 Brainstorm ideas & strategies\n"
            "- 🧠 Explain complex topics simply"
        )
        st.markdown("---")
        st.markdown("#### Built with")
        st.markdown(
            "- 🔄 Multi-model AI (auto-switches if one fails)\n"
            "- 🛡️ Built-in security & content filtering\n"
            "- ⚡ Fast responses with smart caching"
        )
        # --- Model Selector ---
        st.markdown("---")
        models = st.session_state.available_models
        if len(models) > 1:
            st.markdown("#### AI Model")
            model_keys = list(models.keys())
            model_labels = [_model_label(m) for m in model_keys]
            current_idx = (
                model_keys.index(config.llm_model)
                if config.llm_model in model_keys
                else 0
            )
            selected_label = st.radio(
                "Choose model",
                model_labels,
                index=current_idx,
                horizontal=True,
                label_visibility="collapsed",
            )
            selected_idx = model_labels.index(selected_label)
            selected_model = model_keys[selected_idx]
            # Apply swap
            config.llm_model = selected_model
            config.llm_api_key = models[selected_model]
            st.caption(f"Active: `{selected_model}`")
        else:
            st.caption(f"Model: `{config.llm_model}`")

        st.markdown("---")
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.conversation.clear()
            st.session_state.msg_count = 0
            st.rerun()

    # --- Suggestion prompts ---
    SUGGESTIONS = [
        ("✍️", "Write a professional email to follow up with a client"),
        ("💡", "What can AI automation do for my business?"),
        ("🌐", "Translate this paragraph to Vietnamese"),
        ("🧠", "Explain a complex topic in simple terms"),
    ]

    # --- Chat History ---
    conversation: Conversation = st.session_state.conversation

    # --- Welcome section (when chat is empty) ---
    if len(conversation.messages) == 0:
        st.markdown("""
        <div class="welcome-section">
            <div class="welcome-icon">👋</div>
            <h2>How can I help you today?</h2>
            <p class="welcome-sub">
                I'm NoVa, an AI assistant by NoVaSentio.<br>
                Ask me anything — from writing & translation to brainstorming & research.
            </p>
            <div class="capabilities">
                <span class="cap-pill">Writing</span>
                <span class="cap-pill">Translation</span>
                <span class="cap-pill">Research</span>
                <span class="cap-pill">Brainstorming</span>
                <span class="cap-pill">AI Consulting</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Suggestion chips as Streamlit buttons
        cols = st.columns(2)
        for i, (icon, text) in enumerate(SUGGESTIONS):
            with cols[i % 2]:
                if st.button(
                    f"{icon}  {text}",
                    key=f"suggest_{i}",
                    use_container_width=True,
                ):
                    st.session_state.pending_prompt = text
                    st.rerun()

    for msg in conversation.messages:
        with st.chat_message(msg.role):
            st.markdown(msg.content)
            if msg.role == "assistant" and msg.model:
                st.markdown(
                    f'<span class="model-badge">⚡ {msg.model}</span>',
                    unsafe_allow_html=True,
                )

    # --- Check demo limit ---
    if remaining <= 0:
        st.markdown("""
        <div class="limit-card">
            <h3>Demo limit reached</h3>
            <p>You've used all free messages. Come back in a few days or visit our site for more.</p>
            <a href="https://novasentio.com" target="_blank">Visit NoVaSentio →</a>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    # --- Chat Input ---
    # Handle suggestion chip click
    prompt = None
    if "pending_prompt" in st.session_state:
        prompt = st.session_state.pending_prompt
        del st.session_state.pending_prompt

    # Regular chat input (overrides pending if both exist)
    if user_input := st.chat_input("Ask NoVa anything..."):
        prompt = user_input

    if prompt:
        # Rate limit check
        allowed, wait_sec = check_rate_limit()
        if not allowed:
            st.warning(f"⏳ Please wait {wait_sec:.0f}s before sending another message.")
            st.stop()

        # Input safety check
        is_safe, reason = filter_input(prompt)
        if not is_safe:
            st.warning(f"⚠️ {reason}. Please try a different message.")
            st.stop()

        # Show user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Show typing indicator + get response
        with st.chat_message("assistant"):
            # Typing indicator
            typing_placeholder = st.empty()
            typing_placeholder.markdown(
                '<span class="typing-dot"></span>'
                '<span class="typing-dot"></span>'
                '<span class="typing-dot"></span>',
                unsafe_allow_html=True,
            )

            # Call AI
            engine: ChatEngine = st.session_state.engine
            result = engine.chat(conversation, prompt)

            # Clear typing indicator
            typing_placeholder.empty()

            # Sanitize AI response before display
            if result.content:
                result.content = sanitize_output(result.content)

            if result.error:
                # Error display (V6 — no raw traceback)
                st.markdown(f"""
                <div class="error-card">
                    <h4>⚠️ {result.error}</h4>
                    <p><strong>Suggestion:</strong> {result.error_fix}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Simulate typing effect
                response_placeholder = st.empty()
                displayed = ""
                for char in result.content:
                    displayed += char
                    response_placeholder.markdown(displayed + "▌")
                    time.sleep(0.008)  # ~125 chars/sec
                response_placeholder.markdown(result.content)

                # Model badge
                if result.model:
                    badge_text = f"⚡ {result.model}"
                    if result.fallback_used:
                        badge_text += " (fallback)"
                    st.markdown(
                        f'<span class="model-badge">{badge_text}</span>',
                        unsafe_allow_html=True,
                    )

                # Increment demo count
                st.session_state.msg_count += 1

                # Increment cookie via JS
                st.components.v1.html(
                    "<script>if(window.incrementNovaChat) window.incrementNovaChat();</script>",
                    height=0,
                )


if __name__ == "__main__":
    main()
