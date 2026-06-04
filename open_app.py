# -*- coding: utf-8 -*-
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def show_app():
    """앱을 브라우저에서 열고 스크린샷 캡처"""

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1400, 'height': 900})

        print("\n" + "="*70)
        print("Opening Broadcasting Schedule Management App")
        print("="*70 + "\n")

        # Load main page
        print("[*] Loading http://localhost:8501")
        await page.goto('http://localhost:8501', wait_until='networkidle', timeout=30000)
        await page.wait_for_timeout(2000)

        screenshot = Path("c:/ykc/app_running.png")
        await page.screenshot(path=str(screenshot), full_page=True)

        print("[OK] App is running!")
        print(f"[OK] Screenshot: {screenshot}\n")

        # Get page info
        title = await page.title()
        url = page.url
        body_text = await page.inner_text('body')

        print(f"Page Title: {title}")
        print(f"Page URL: {url}")
        print(f"Page has Korean text: {'편성' in body_text}\n")

        print("="*70)
        print("App is ready! Open in browser: http://localhost:8501")
        print("="*70)

        await browser.close()

if __name__ == "__main__":
    asyncio.run(show_app())
