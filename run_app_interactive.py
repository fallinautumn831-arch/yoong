# -*- coding: utf-8 -*-
"""Interactive app demonstration"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def run_app():
    """Run and interact with the app"""

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1400, 'height': 900})

        print("\n" + "="*70)
        print("Broadcasting Schedule Management App - Live Demo")
        print("="*70 + "\n")

        # Load main page
        print("[1] Loading main page...")
        await page.goto('http://localhost:8501', wait_until='networkidle', timeout=30000)
        await page.wait_for_timeout(3000)

        screenshot1 = Path("c:/ykc/demo_01_main.png")
        await page.screenshot(path=str(screenshot1), full_page=True)
        print(f"[OK] Main page loaded")
        print(f"     Screenshot: {screenshot1}\n")

        # Navigate to schedule page
        print("[2] Navigate to Schedule page...")
        await page.click('text=편성표')
        await page.wait_for_timeout(2000)

        screenshot2 = Path("c:/ykc/demo_02_schedule.png")
        await page.screenshot(path=str(screenshot2), full_page=True)
        print(f"[OK] Schedule page loaded")
        print(f"     Screenshot: {screenshot2}\n")

        # Navigate to registration form
        print("[3] Navigate to Registration form...")
        await page.click('text=편성 등록')
        await page.wait_for_timeout(2000)

        screenshot3 = Path("c:/ykc/demo_03_form.png")
        await page.screenshot(path=str(screenshot3), full_page=True)
        print(f"[OK] Registration form loaded")
        print(f"     Screenshot: {screenshot3}\n")

        # Fill form
        print("[4] Filling form fields...")

        # Find product search field and enter product name
        try:
            await page.click('input[placeholder*="검색"]')
            await page.type('input[placeholder*="검색"]', '패션')
            await page.wait_for_timeout(1000)
            print("     [*] Product search: '패션' entered")
        except:
            print("     [!] Product search field not found")

        # Find and fill host name
        try:
            inputs = await page.query_selector_all('input[type="text"]')
            if len(inputs) > 0:
                await inputs[-1].click()
                await inputs[-1].type('홍길동')
                print("     [*] Host name: '홍길동' entered")
        except:
            print("     [!] Host name field not found")

        # Scroll down to see more of the form
        await page.evaluate('window.scrollBy(0, 300)')
        await page.wait_for_timeout(1000)

        screenshot4 = Path("c:/ykc/demo_04_form_filled.png")
        await page.screenshot(path=str(screenshot4), full_page=True)
        print(f"     Screenshot: {screenshot4}\n")

        # Go back to schedule and show final state
        print("[5] Return to Schedule page...")
        await page.click('text=편성표')
        await page.wait_for_timeout(2000)

        screenshot5 = Path("c:/ykc/demo_05_final_schedule.png")
        await page.screenshot(path=str(screenshot5), full_page=True)
        print(f"[OK] Final schedule page state")
        print(f"     Screenshot: {screenshot5}\n")

        print("="*70)
        print("Demo Complete! All screenshots saved.")
        print("="*70)
        print("\nGenerated Files:")
        print(f"   1. {screenshot1}")
        print(f"   2. {screenshot2}")
        print(f"   3. {screenshot3}")
        print(f"   4. {screenshot4}")
        print(f"   5. {screenshot5}\n")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run_app())
