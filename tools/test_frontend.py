import os
import subprocess
import time
from playwright.sync_api import sync_playwright

# Inject local lib path for Chromium OS dependencies
local_lib = os.path.expanduser("~/.local/lib")
os.environ["LD_LIBRARY_PATH"] = f"{local_lib}:" + os.environ.get("LD_LIBRARY_PATH", "")

def test_frontend():
    os.makedirs("tests/screenshots", exist_ok=True)
    
    print("Starting FastAPI backend...")
    backend_process = subprocess.Popen(["python", "-m", "uvicorn", "backend.api.main:app", "--port", "8000"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    
    print("Starting Vite server...")
    vite_process = subprocess.Popen(["npm", "run", "dev"], cwd="frontend", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3) # Wait for server to start
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            print("Navigating to local Vite app...")
            page.goto("http://localhost:5173", timeout=15000)
            
            print("Taking Portal screenshot...")
            page.screenshot(path="tests/screenshots/portal.png")
            
            print("Filling form...")
            page.fill("input[aria-label='Name']", "Test User")
            page.fill("input[aria-label='Birth Place']", "Madurai")
            time.sleep(1) # wait for API call
            
            # Select first place
            page.click("li:first-child")
            
            print("Taking Tamil toggle screenshot...")
            page.click("button[aria-label='English Language']")
            time.sleep(1)
            page.screenshot(path="tests/screenshots/tamil_toggle.png")
            
            print("Triggering Cosmic Scene...")
            page.click("button[aria-label='Enter Cosmos']")
            time.sleep(3) # Wait for 3D load
            page.screenshot(path="tests/screenshots/cosmic_scene.png")
            
            browser.close()
            print("Frontend tests completed successfully.")
    except Exception as e:
        print(f"Playwright test failed: {e}")
        raise e
    finally:
        vite_process.terminate()
        vite_process.wait()
        backend_process.terminate()
        backend_process.wait()

if __name__ == "__main__":
    test_frontend()
