import os
import sys
import time
import requests
from playwright.sync_api import sync_playwright

# Inject local lib path for Chromium OS dependencies
local_lib = os.path.expanduser("~/.local/lib")
os.environ["LD_LIBRARY_PATH"] = f"{local_lib}:" + os.environ.get("LD_LIBRARY_PATH", "")

def run_qa_audit():
    os.makedirs("tests/screenshots", exist_ok=True)
    
    print("Testing backend endpoints...")
    # Test health
    resp = requests.get("http://localhost:8000/api/health")
    assert resp.status_code == 200, "Health check failed"

    # Test PDF generation (Tamil and English)
    req_data = {
        "query_data": {
            "name": "Sita",
            "gender": "female",
            "year": 1990,
            "month": 5,
            "day": 15,
            "hour": 10,
            "minute": 30,
            "lat": 9.9252,
            "lon": 78.1198,
            "tz_offset": 5.5
        },
        "lang": "en"
    }

    for lang in ["ta", "en"]:
        req_data["lang"] = lang
        print(f"Generating PDF for language {lang}...")
        resp = requests.post("http://localhost:8000/api/report/pdf", json=req_data)
        if resp.status_code != 200:
            print(f"PDF generation failed for {lang}: {resp.text}")
            sys.exit(1)
        pdf_path = f"tests/screenshots/report_{lang}.pdf"
        with open(pdf_path, "wb") as f:
            f.write(resp.content)
        size_kb = len(resp.content) / 1024
        print(f"PDF {lang} generated: {size_kb:.2f} KB")

    # Run Playwright tests
    print("Starting Playwright tests...")
    try:
        with sync_playwright() as p:
            # Emulate Android device
            pixel = p.devices['Pixel 5']
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(**pixel)
            page = context.new_page()

            console_errors = []
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: console_errors.append(err.message))

            page.goto("http://localhost:5173", timeout=15000)
            page.screenshot(path="tests/screenshots/qa_portal.png")

            print("Filling form...")
            page.fill("input[aria-label='Name']", "QA User")
            page.fill("input[aria-label='Birth Place']", "Madurai")
            page.wait_for_timeout(2000)
            
            # Select first place
            page.click("li:first-child")
            
            # Tamil toggle
            print("Taking Tamil toggle screenshot...")
            try:
                page.click("button[aria-label='English Language']")
                page.wait_for_timeout(1000)
            except Exception as e:
                print("Could not click Tamil toggle:", e)
            page.screenshot(path="tests/screenshots/qa_tamil_toggle.png")

            # Enter Cosmos
            print("Triggering Cosmic Scene...")
            page.click("button[aria-label='Enter Cosmos']")
            page.wait_for_timeout(5000)
            page.screenshot(path="tests/screenshots/qa_cosmic_scene.png")

            # Enable VR/Stereo mode
            print("Trying to enter Stereo/VR mode...")
            try:
                # Look for the VR button
                vr_button = page.locator("text=/enter vr|stereo|cardboard/i").first
                if vr_button.is_visible():
                    vr_button.click()
                    page.wait_for_timeout(2000)
                    page.screenshot(path="tests/screenshots/qa_vr_stereo.png")
                else:
                    print("VR/Stereo button not found.")
            except Exception as e:
                print(f"Error clicking VR/Stereo button: {e}")

            browser.close()

            if console_errors:
                print(f"Found {len(console_errors)} console errors!")
                for err in console_errors:
                    print(f" - {err}")
            else:
                print("Zero console errors.")

    except Exception as e:
        print(f"Playwright test failed: {e}")

if __name__ == "__main__":
    run_qa_audit()
