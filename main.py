import asyncio
import os
import re

from playwright.async_api import Playwright, async_playwright


async def run(playwright: Playwright):
    if not os.path.exists("docs"):
        os.makedirs("docs")
    chromium = playwright.chromium
    browser = await chromium.launch(
        headless=False, args=["--blink-settings=imagesEnabled=false"]
    )
    context = await browser.new_context(
        permissions=["clipboard-read", "clipboard-write"]
    )
    page = await context.new_page()
    await page.goto("https://docs.somnia.network")

    while True:
        header = await page.locator("h1.text-2xl").inner_text()
        print("Header:", header)
        cleaned_file_name = (
            re.sub(r'[\\/*?:"<>|]', "", header).strip().replace(" ", "_")
        )
        
        copy_button = page.locator("button[aria-label='Copy page']")
        await copy_button.scroll_into_view_if_needed()
        await copy_button.click()
        await page.wait_for_timeout(500)
        await page.bring_to_front()

        copied_text = await page.evaluate("navigator.clipboard.readText()")

        file_path = os.path.join(os.getcwd(), "docs", f"{cleaned_file_name}.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(copied_text)

        next_page_url = page.locator("a.group[href]").filter(has_text="Next")

        if await next_page_url.count() > 0:
            href_value = await next_page_url.get_attribute("href")
            next_url = f"https://docs.somnia.network{href_value}"
            await page.goto(next_url)
        else:
            break
    await browser.close()


async def main():
    async with async_playwright() as playwright:
        await run(playwright)


asyncio.run(main())
