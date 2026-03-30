import time
import streamlit as st
import os

RATE_LIMIT_SECONDS = int(os.getenv("RATE_LIMIT_SECONDS", "5"))

def check_rate_limit(cooldown_sec: int = None) -> tuple[bool, float]:
    """Check if user can make a request. Returns (allowed, wait_seconds)."""
    if cooldown_sec is None:
        cooldown_sec = RATE_LIMIT_SECONDS
    now = time.time()
    last = st.session_state.get("_last_request", 0)
    elapsed = now - last
    if elapsed < cooldown_sec:
        return False, cooldown_sec - elapsed
    st.session_state["_last_request"] = now
    return True, 0.0
