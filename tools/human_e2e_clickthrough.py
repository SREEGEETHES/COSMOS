import asyncio
import os
import sys
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        # Use Android Chrome settings
        browser = await p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-setuid-sandbox'])
        context = await browser.new_context(
            viewport={'width': 390, 'height': 844},
            is_mobile=True,
            has_touch=True,
            user_agent='Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.91 Mobile Safari/537.36'
        )
        page = await context.new_page()
        
        errors = []
        def handle_console(msg):
            if msg.type == "error":
                if "No runtimes supported" not in msg.text and "XR" not in msg.text:
                    errors.append(f"Console error: {msg.text}")
        
        def handle_pageerror(err):
            err_str = str(err)
            if "configuration is not supported" not in err_str and "XR" not in err_str:
                errors.append(f"Page error: {err_str}")

        page.on("console", handle_console)
        page.on("pageerror", handle_pageerror)
        page.on("response", lambda res: errors.append(f"API Error {res.status}: {res.url}") if res.status >= 400 and res.status != 404 and "/api/" in res.url else None) # Ignore 404 for missing icons

        await page.goto("http://localhost:5173")
        
        # Switch language
        await page.click("button[aria-label='English Language']")
        
        # Fill details
        await page.fill("input[aria-label='Name']", "Test User")
        await page.fill("input[aria-label='Birth Date']", "1990-05-15")
        await page.fill("input[aria-label='Birth Time']", "14:30")
        
        # Place autocomplete
        await page.fill("input[aria-label='Birth Place']", "Chennai")
        await page.wait_for_selector("text=Chennai, IN", timeout=5000)
        await page.click("text=Chennai, IN")
        
        # Submit
        await page.click("button[aria-label='Enter Cosmos']")
        
        # Wait for cosmic scene
        await page.wait_for_selector("text=Explore the Planets", timeout=15000)
        
        # Validate dock
        dock_btn_next = await page.locator("button#btn-next-stage").bounding_box()
        assert dock_btn_next is not None, "Next button not found"
        assert dock_btn_next['y'] + dock_btn_next['height'] <= 844, f"Next button off-screen: {dock_btn_next}"
        
        dock_btn_vr = await page.locator("button#btn-vr-mode").bounding_box()
        assert dock_btn_vr is not None, "VR button not found"
        assert dock_btn_vr['y'] + dock_btn_vr['height'] <= 844, f"VR button off-screen"

        dock_btn_ar = await page.locator("button#btn-ar-sky").bounding_box()
        assert dock_btn_ar is not None, "AR button not found"
        assert dock_btn_ar['y'] + dock_btn_ar['height'] <= 844, f"AR button off-screen"

        dock_btn_2d = await page.locator("button#btn-2d-chart").bounding_box()
        assert dock_btn_2d is not None, "2D Chart button not found"
        assert dock_btn_2d['y'] + dock_btn_2d['height'] <= 844, f"2D Chart button off-screen"

        dock_btn_pdf = await page.locator("button#btn-pdf-report").bounding_box()
        assert dock_btn_pdf is not None, "PDF button not found"
        assert dock_btn_pdf['y'] + dock_btn_pdf['height'] <= 844, f"PDF button off-screen"

        print("Testing interactive planets...")
        # Actually clicking a planet in canvas is tricky. We'll click the canvas center roughly.
        await page.mouse.click(195, 400)
        await asyncio.sleep(1)

        print("Clicking Next/Stage...")
        await page.click("button#btn-next-stage")
        await asyncio.sleep(0.5)

        print("Clicking 2D Chart...")
        await page.click("button#btn-2d-chart")
        await page.wait_for_selector("text=Birth Chart", timeout=5000)
        # Close chart modal
        await page.click("button:has-text('Close')")
        await asyncio.sleep(0.5)

        print("Clicking PDF Report...")
        # Handle download
        async with page.expect_download() as download_info:
            await page.click("button#btn-pdf-report")
        download = await download_info.value
        assert download is not None, "PDF Download failed"
        assert download.suggested_filename.endswith(".pdf"), "Not a PDF file"
        print(f"Downloaded {download.suggested_filename}")

        print("Clicking VR Mode...")
        await page.click("button#btn-vr-mode")
        await asyncio.sleep(1)
        # Exit VR
        # The exit VR button might be native or injected. WebXR emulator handles this usually, 
        # but since we are headless Chrome without immersive-vr, it might just fallback or do nothing.
        
        print("Clicking AR Sky...")
        await page.click("button#btn-ar-sky")
        await asyncio.sleep(1)

        if errors:
            print("Errors encountered:")
            for e in errors:
                print(e)
            sys.exit(1)
        
        print("All steps passed successfully!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
