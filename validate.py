"""
NoVa ChatBot — Pre-run Validation (5-layer, fail fast)
Checks: Python version, packages, .env keys, folders, network.
"""

import sys
import importlib
import os
from pathlib import Path


# --- Required packages ---
REQUIRED_PACKAGES = {
    "streamlit": "streamlit",
    "litellm": "litellm",
    "loguru": "loguru",
}

# --- API key alternatives (need at least 1) ---
API_KEY_GROUPS = [
    {
        "name": "AI Provider",
        "keys": ["GOOGLE_AI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY"],
        "hint": "Set at least one: GOOGLE_AI_API_KEY (Gemini) or ANTHROPIC_API_KEY (Claude) in .env",
    }
]


def validate_full_setup() -> list[str]:
    """
    Run all 5 validation layers. Returns list of error strings.
    Empty list = all good. Non-empty = show all errors at once (V3 fail fast).
    """
    errors = []

    # [V1] Python version >= 3.11
    if sys.version_info < (3, 11):
        errors.append(
            f"[Python] Version {sys.version} too old. "
            f"Need 3.11+. Install: https://python.org/downloads/"
        )

    # [V2] Required packages
    for display_name, import_name in REQUIRED_PACKAGES.items():
        try:
            importlib.import_module(import_name)
        except ImportError:
            errors.append(
                f"[Package] Missing '{display_name}'. "
                f"Fix: pip install {display_name}"
            )

    # [V3] .env keys — need at least 1 AI key
    # Load .env first
    try:
        from dotenv import load_dotenv
        local_env = Path(__file__).parent / ".env"
        shared_env = Path(__file__).parent.parent.parent.parent / "cc-scripts" / ".env"
        if local_env.exists():
            load_dotenv(local_env)
        elif shared_env.exists():
            load_dotenv(shared_env)
    except ImportError:
        pass

    for group in API_KEY_GROUPS:
        found = any(os.getenv(k) for k in group["keys"])
        if not found:
            errors.append(f"[API Key] {group['name']}: none found. {group['hint']}")

    # [V4] Folders (project structure)
    project_dir = Path(__file__).parent
    core_dir = project_dir / "core"
    if not core_dir.exists():
        errors.append(
            f"[Folder] Missing 'core/' directory at {project_dir}. "
            f"Fix: mkdir core"
        )

    # [V5] Network (lightweight — just check DNS, skip if offline OK)
    try:
        import socket
        socket.create_connection(("generativelanguage.googleapis.com", 443), timeout=5)
    except (OSError, socket.timeout):
        try:
            socket.create_connection(("api.anthropic.com", 443), timeout=5)
        except (OSError, socket.timeout):
            errors.append(
                "[Network] Cannot reach AI API servers. "
                "Check internet connection and firewall."
            )

    return errors


def print_validation_result(errors: list[str]) -> bool:
    """Print validation results. Returns True if all passed."""
    if not errors:
        print("✅ All validation checks passed!")
        return True
    else:
        print(f"❌ {len(errors)} validation error(s) found:\n")
        for i, err in enumerate(errors, 1):
            print(f"  {i}. {err}")
        print("\nFix the above issues and try again.")
        return False


if __name__ == "__main__":
    errors = validate_full_setup()
    ok = print_validation_result(errors)
    if not ok:
        sys.exit(1)
