# tests/conftest.py
"""
Create a Remote WebDriver on BrowserStack for each target using Selenium 4 Options.
"""
import pytest
from selenium.webdriver import Remote
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from utils.capabilities import TARGETS, inject_bstack_auth, bstack_hub_url


def _make_options(caps: dict):
    browser = (caps.get("browserName") or "").lower()
    opts = FirefoxOptions() if browser == "firefox" else ChromeOptions()
    for k, v in caps.items():
        opts.set_capability(k, v)
    return opts


@pytest.fixture(params=list(TARGETS.keys()))
def driver(request):
    target_name = request.param
    caps = inject_bstack_auth(TARGETS[target_name], session_name=f"tests::{target_name}")
    options = _make_options(caps)
    drv = Remote(command_executor=bstack_hub_url(), options=options)
    yield drv
    drv.quit()
