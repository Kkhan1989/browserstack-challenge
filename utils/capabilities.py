"""
capabilities.py
---------------
Defines BrowserStack hub URL and target environments.
Injects credentials + metadata into capabilities at runtime.
"""

from utils.env import get_bs_auth

def bstack_hub_url() -> str:
    return "https://hub.browserstack.com/wd/hub"

def inject_bstack_auth(caps: dict, *, session_name: str = "pytest session") -> dict:
    """
    Attach BrowserStack auth + useful metadata to capabilities.
    """
    user, key = get_bs_auth()
    merged = dict(caps)  # copy to avoid mutating original
    opts = dict(merged.get("bstack:options", {}))
    opts.update({
        "userName": user,
        "accessKey": key,
        "projectName": "BStack Demo",
        "buildName": "Challenge - Pytest",
        "sessionName": session_name,
        # extras for debug visibility
        "debug": True,
        "networkLogs": True,
        "consoleLogs": "info",
    })
    merged["bstack:options"] = opts
    return merged

# Three target environments
TARGETS = {
    "win10_chrome": {
        "browserName": "Chrome",
        "browserVersion": "latest",
        "bstack:options": {"os": "Windows", "osVersion": "10"},

    },
   "macos_ventura_firefox": {
    "browserName": "Firefox",
    "browserVersion": "latest",
    "bstack:options": {
        "os": "OS X",
        "osVersion": "Ventura",
        # (keep these if you already have them; they’re fine)
        "seleniumVersion": "4.23.0",
        "idleTimeout": 120,
        "consoleLogs": "info",
        "networkLogs": True,
        "debug": True,
    },
    "moz:firefoxOptions": {}
    },

   "samsung_s22": {
    "browserName": "Chrome",
    "bstack:options": {
        "deviceName": "Samsung Galaxy S22",
        "osVersion": "12.0",      # 12.0 or 13.0 are both fine if your account shows them
        "realMobile": "true",
        "networkLogs": True
    },
},

}
