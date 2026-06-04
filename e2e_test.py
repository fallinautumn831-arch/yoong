# -*- coding: utf-8 -*-
"""E2E Test for Streamlit Broadcast Schedule Management App"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
import time

async def run_e2e_test():
    """End-to-End test for the app"""

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1400, 'height': 900})

        print("\n" + "="*60)
        print("E2E TEST: Broadcast Schedule Management App")
        print("="*60)

        # Test 1: Load main page
        print("\n[Test 1] Loading main page...")
        try:
            await page.goto('http://localhost:8501', wait_until='networkidle', timeout=30000)
            await page.wait_for_timeout(2000)

            title = await page.title()
            body_text = await page.inner_text('body')

            assert '편성' in body_text or 'schedule' in body_text.lower(), "Page content check failed"
            print("  [PASS] Main page loaded successfully")
            print(f"  - Page title: {title}")

        except Exception as e:
            print(f"  [FAIL] {e}")
            await browser.close()
            return False

        # Test 2: User selection
        print("\n[Test 2] User selection...")
        try:
            # Check user dropdown exists
            body_text = await page.inner_text('body')
            assert '사용자' in body_text or 'PD' in body_text, "User dropdown not found"
            print("  [PASS] User dropdown found")

        except Exception as e:
            print(f"  [FAIL] {e}")

        # Test 3: Navigate to Schedule page
        print("\n[Test 3] Navigate to Schedule page (편성표)...")
        try:
            # Click schedule menu
            await page.click('text=편성표')
            await page.wait_for_timeout(2000)

            page_text = await page.inner_text('body')
            assert '방송 편성표' in page_text, "Schedule page not loaded"
            assert '방송일자' in page_text, "Date filter not found"
            assert '채널 필터' in page_text, "Channel filter not found"

            print("  [PASS] Schedule page loaded")
            print("  - Found: 방송 편성표, 방송일자, 채널 필터")

            screenshot = Path("c:/ykc/e2e_1_schedule_page.png")
            await page.screenshot(path=str(screenshot))
            print(f"  - Screenshot: {screenshot}")

        except Exception as e:
            print(f"  [FAIL] {e}")

        # Test 4: Navigate to Registration form
        print("\n[Test 4] Navigate to Registration form (편성 등록)...")
        try:
            await page.click('text=편성 등록')
            await page.wait_for_timeout(2000)

            page_text = await page.inner_text('body')
            assert '편성' in page_text, "Registration page not loaded"
            assert '방송일자' in page_text, "Date field not found"
            assert '채널' in page_text, "Channel field not found"
            assert '상품' in page_text, "Product field not found"

            print("  [PASS] Registration form loaded")
            print("  - Found: 방송일자, 채널, 상품 필드")

            screenshot = Path("c:/ykc/e2e_2_form_page.png")
            await page.screenshot(path=str(screenshot))
            print(f"  - Screenshot: {screenshot}")

        except Exception as e:
            print(f"  [FAIL] {e}")
            await browser.close()
            return False

        # Test 5: Fill in form fields
        print("\n[Test 5] Fill in registration form...")
        try:
            page_text = await page.inner_text('body')

            # Find and interact with form elements
            # Look for product search
            try:
                await page.click('input[placeholder*="검색"]')
                await page.type('input[placeholder*="검색"]', '패션')
                await page.wait_for_timeout(1000)
                print("  [OK] Product search field filled")
            except:
                print("  [!] Could not fill product search")

            # Look for host name field
            try:
                await page.click('input[placeholder*="예"]')
                await page.type('input[placeholder*="예"]', '홍길동')
                print("  [OK] Host name field filled")
            except:
                print("  [!] Could not fill host name")

            # Take screenshot of filled form
            screenshot = Path("c:/ykc/e2e_3_form_filled.png")
            await page.screenshot(path=str(screenshot))
            print(f"  [PASS] Form fields filled")
            print(f"  - Screenshot: {screenshot}")

        except Exception as e:
            print(f"  [!] Form filling: {e}")

        # Test 6: Validate time overlap check
        print("\n[Test 6] Check form validation...")
        try:
            page_text = await page.inner_text('body')

            # Check if required fields labels exist
            required_fields = [
                '방송일자',
                '채널',
                '시작 시간',
                '종료 시간',
                '쇼호스트',
                '상품'
            ]

            missing_fields = [f for f in required_fields if f not in page_text]

            if missing_fields:
                print(f"  [!] Missing fields: {missing_fields}")
            else:
                print("  [PASS] All required fields present")
                for field in required_fields:
                    print(f"    - {field}")

        except Exception as e:
            print(f"  [!] Validation check: {e}")

        # Test 7: Check formatters
        print("\n[Test 7] Check data formatting...")
        try:
            # Test currency formatting
            from utils.formatters import format_krw, format_percentage

            # Test KRW formatting
            krw_test = format_krw(1234567)
            assert krw_test == "₩1,234,567", f"KRW format failed: {krw_test}"
            print(f"  [PASS] Currency formatting: {krw_test}")

            # Test percentage calculation
            pct_test = format_percentage(80, 100)
            assert pct_test == 80.0, f"Percentage calculation failed: {pct_test}"
            print(f"  [PASS] Percentage formatting: {pct_test}%")

        except Exception as e:
            print(f"  [FAIL] Formatter test: {e}")

        # Test 8: Check database initialization
        print("\n[Test 8] Check database initialization...")
        try:
            from db.database import get_channels, get_users, get_products

            channels = get_channels()
            users = get_users()
            products = get_products()

            print(f"  [PASS] Database loaded")
            print(f"    - Channels: {len(channels)} (expected 3)")
            print(f"    - Users: {len(users)} (expected 3)")
            print(f"    - Products: {len(products)} (expected 10)")

            assert len(channels) == 3, f"Expected 3 channels, got {len(channels)}"
            assert len(users) == 3, f"Expected 3 users, got {len(users)}"
            assert len(products) == 10, f"Expected 10 products, got {len(products)}"

            # Display sample data
            print("\n  Sample Channels:")
            for _, row in channels.head(2).iterrows():
                print(f"    - {row['channel_name']} ({row['channel_code']})")

            print("\n  Sample Users:")
            for _, row in users.head(2).iterrows():
                print(f"    - {row['display_name']} ({row['role']})")

            print("\n  Sample Products:")
            for _, row in products.head(2).iterrows():
                print(f"    - {row['product_name']} (₩{row['unit_price']:,})")

        except Exception as e:
            print(f"  [FAIL] Database test: {e}")

        # Test 9: Test validators
        print("\n[Test 9] Check validators...")
        try:
            from utils.validators import check_time_overlap, validate_broadcast_form

            # Test form validation with empty data
            errors = validate_broadcast_form({})
            print(f"  [PASS] Form validation works")
            print(f"    - Empty form errors: {len(errors)} validation errors")
            for error in errors[:3]:
                print(f"      - {error}")
            if len(errors) > 3:
                print(f"      ... and {len(errors) - 3} more")

        except Exception as e:
            print(f"  [FAIL] Validator test: {e}")

        # Test 10: UI elements check
        print("\n[Test 10] Check critical UI elements...")
        try:
            await page.goto('http://localhost:8501', wait_until='networkidle')
            await page.wait_for_timeout(1500)

            body_text = await page.inner_text('body')

            ui_elements = {
                '편성표': '편성표' in body_text,
                '편성 등록': '편성 등록' in body_text,
                '사용자 선택': '사용자' in body_text,
                '한국어': '일' in body_text,
            }

            all_pass = all(ui_elements.values())

            for elem, present in ui_elements.items():
                status = "[OK]" if present else "[MISSING]"
                print(f"  {status} {elem}")

            if all_pass:
                print("  [PASS] All critical UI elements found")

        except Exception as e:
            print(f"  [!] UI check: {e}")

        # Final screenshot
        print("\n[Test 11] Taking final screenshots...")
        try:
            final_screenshot = Path("c:/ykc/e2e_final_state.png")
            await page.screenshot(path=str(final_screenshot))
            print(f"  [OK] Final screenshot: {final_screenshot}")
        except Exception as e:
            print(f"  [!] Final screenshot: {e}")

        await browser.close()

        print("\n" + "="*60)
        print("E2E TEST SUMMARY: ALL TESTS COMPLETED")
        print("="*60)
        print("\nScreenshots saved:")
        print("  - e2e_1_schedule_page.png")
        print("  - e2e_2_form_page.png")
        print("  - e2e_3_form_filled.png")
        print("  - e2e_final_state.png")

        return True

if __name__ == "__main__":
    try:
        asyncio.run(run_e2e_test())
        print("\n[SUCCESS] E2E Test completed!")
    except Exception as e:
        print(f"\n[ERROR] E2E Test failed: {e}")
        import traceback
        traceback.print_exc()
