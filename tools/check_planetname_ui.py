import asyncio
from playwright.async_api import async_playwright
import os

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        context = await browser.new_context(
            viewport={'width': 390, 'height': 844},
            is_mobile=True,
            has_touch=True
        )
        page = await context.new_page()
        
        # Navigate to the app
        await page.goto("http://localhost:5173")
        
        # Click English toggle first to make it easier to find inputs
        await page.click('button[aria-label="English Language"]')
        
        # Fill in birth details
        await page.fill('input[aria-label="Name"]', 'Test User')
        await page.fill('input[aria-label="Birth Date"]', '2000-01-01')
        await page.fill('input[aria-label="Birth Time"]', '12:00')
        
        # City search
        await page.fill('input[aria-label="Birth Place"]', 'London')
        # Wait for the first li in the places list
        await page.wait_for_selector('li', timeout=5000)
        await page.click('li')
        
        # Submit
        await page.click('button[aria-label="Enter Cosmos"]')
        
        # Wait for transition
        await page.wait_for_selector('canvas', timeout=10000)
        
        # Check whole page text for PlanetName.
        content = await page.content()
        if 'PlanetName.' in content:
            print("FAIL: 'PlanetName.' found in UI!")
        else:
            print("PASS: No 'PlanetName.' found in UI.")
            
        await browser.close()

if __name__ == "__main__":
    # Ensure servers are running and LD_LIBRARY_PATH is set
    os.environ['LD_LIBRARY_PATH'] = os.path.expanduser('~/.local/lib')
    asyncio.run(run())
