import os
from playwright.sync_api import sync_playwright

os.environ["LD_LIBRARY_PATH"] = os.path.expanduser("~/.local/lib") + ":" + os.environ.get("LD_LIBRARY_PATH", "")

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        print("Playwright launched successfully via os.environ!")
        browser.close()
except Exception as e:
    print(f"Failed: {e}")
