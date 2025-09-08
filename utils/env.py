"""
env.py
--------
Central place to load environment variables.
This ensures both local runs (via .env) and Jenkins (via credentials) work.
"""

import os
from dotenv import load_dotenv

# Load .env when present (no-op on Jenkins where env vars are injected)
load_dotenv()

def get_bs_auth() -> tuple[str, str]:
    """
    Get BrowserStack Automate credentials.
    Primary: BROWSERSTACK_USERNAME / BROWSERSTACK_ACCESS_KEY
    Fallback: BSTACK_TRIAL_USERNAME / BSTACK_TRIAL_ACCESS_KEY (legacy names)
    """
    user = os.getenv("BROWSERSTACK_USERNAME") or os.getenv("BSTACK_TRIAL_USERNAME")
    key = os.getenv("BROWSERSTACK_ACCESS_KEY") or os.getenv("BSTACK_TRIAL_ACCESS_KEY")
    if not user or not key:
        raise RuntimeError(
            "Missing BrowserStack creds. "
            "Set BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY "
            "(or legacy BSTACK_TRIAL_USERNAME / BSTACK_TRIAL_ACCESS_KEY)."
        )
    return user, key

def get_demo_creds() -> tuple[str, str]:
    """
    Get demo site credentials.
    Default to demouser/testingisfun99 if not overridden.
    """
    user = os.getenv("BSTACK_DEMO_USERNAME", "demouser")
    pw   = os.getenv("BSTACK_DEMO_PASSWORD", "testingisfun99")
    return user, pw
