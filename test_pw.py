import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch()
            await browser.close()
            print("Playwright launched successfully.")
        except Exception as e:
            print("Playwright launch failed:", e)

if __name__ == '__main__':
    asyncio.run(main())
