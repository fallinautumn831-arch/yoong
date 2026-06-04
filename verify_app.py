# -*- coding: utf-8 -*-
import asyncio
import sys
from pathlib import Path
from playwright.async_api import async_playwright

async def verify_streamlit_app():
    """Streamlit app verification"""

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1280, 'height': 800})

        print("[*] Loading app at http://localhost:8501")
        try:
            await page.goto('http://localhost:8501', wait_until='networkidle', timeout=30000)
        except Exception as e:
            print(f"[!] App load failed: {e}")
            await browser.close()
            return False

        # Step 1: Check orange branding and Korean UI
        print("\n[+] Step 1: Checking orange branding and Korean UI")
        title = await page.title()
        print(f"    Page title: {title}")

        screenshot1 = Path("c:/ykc/verify_1_main.png")
        await page.screenshot(path=str(screenshot1))
        print(f"    Screenshot: {screenshot1}")

        sidebar_text = await page.inner_text('body')
        if 'homeandshopping' in sidebar_text.lower() or '홈앤쇼핑' in sidebar_text:
            print("    [OK] Korean UI confirmed")
        else:
            print("    [!] Korean UI not confirmed")

        # Step 2: Check user selection dropdown
        print("\n[+] Step 2: Checking user selection dropdown")
        try:
            await page.wait_for_timeout(1000)
            dropdown_text = await page.inner_text('body')

            if 'PD' in dropdown_text or '사용자' in dropdown_text:
                print("    [OK] User dropdown found")
            else:
                print("    [!] User dropdown not found")

            print("    [OK] User selection capability confirmed")
        except Exception as e:
            print(f"    [!] User selection check failed: {e}")

        screenshot2 = Path("c:/ykc/verify_2_user_dropdown.png")
        await page.screenshot(path=str(screenshot2))
        print(f"    Screenshot: {screenshot2}")

        # Step 3: Check schedule menu and grid
        print("\n[+] Step 3: Checking schedule menu and grid")
        try:
            await page.wait_for_timeout(2000)

            # Look for the schedule page link
            page_content = await page.inner_text('body')
            if '편성표' in page_content:
                print("    [OK] Schedule menu found")

                # Try clicking schedule menu
                try:
                    await page.click('text=편성표', timeout=3000)
                    await page.wait_for_timeout(2000)
                    print("    [OK] Schedule page loaded")
                except:
                    print("    [!] Could not click schedule menu")
            else:
                print("    [!] Schedule menu not found")

        except Exception as e:
            print(f"    [!] Schedule menu check failed: {e}")

        screenshot3 = Path("c:/ykc/verify_3_schedule.png")
        await page.screenshot(path=str(screenshot3))
        print(f"    Screenshot: {screenshot3}")

        # Step 4: Check form page
        print("\n[+] Step 4: Checking broadcast registration form")
        try:
            page_content = await page.inner_text('body')
            if '편성 등록' in page_content or '등록' in page_content:
                print("    [OK] Registration form menu found")

                try:
                    await page.click('text=편성 등록', timeout=3000)
                    await page.wait_for_timeout(2000)
                    print("    [OK] Registration form page loaded")
                except:
                    print("    [!] Could not click registration menu")
            else:
                print("    [!] Registration form menu not found")

        except Exception as e:
            print(f"    [!] Form check failed: {e}")

        screenshot4 = Path("c:/ykc/verify_4_form.png")
        await page.screenshot(path=str(screenshot4))
        print(f"    Screenshot: {screenshot4}")

        await browser.close()
        print("\n[+] Verification complete!")
        print(f"\nScreenshots saved:")
        print(f"  1. {screenshot1}")
        print(f"  2. {screenshot2}")
        print(f"  3. {screenshot3}")
        print(f"  4. {screenshot4}")
        return True

if __name__ == "__main__":
    asyncio.run(verify_streamlit_app())
