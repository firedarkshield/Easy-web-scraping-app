import asyncio
from playwright.async_api import async_playwright, Playwright, Browser, BrowserContext

async def launch_browser(headless : bool, playwright : Playwright) -> Browser:
    chromium = playwright.chromium
    browser = await chromium.launch(
        headless=headless
    )
    return browser

async def create_browser_context(browser : Browser) -> BrowserContext:
    context = await browser.new_context() 
    return context

async def close_browser_context(context : BrowserContext) -> None:
    await context.close()

async def close_browser(browser : Browser) ->  None:
    await browser.close()

# lancement pour test
"""
async def main():
    async with async_playwright() as playwright:
        browser = await launch_browser(headless=False, playwright=playwright)
        context = await get_browser_context(browser=browser)
        page = await context.new_page()
        await page.pause()
        await close_browser_context(context=context)
        await close_browser(browser=browser)

asyncio.run(main())
"""
