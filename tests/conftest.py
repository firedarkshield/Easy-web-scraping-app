import pytest_asyncio
from playwright.async_api import async_playwright
from app.browser.browser_manager import launch_browser, create_browser_context, close_browser, close_browser_context
from app.browser.page_manager import create_new_page, close_page

@pytest_asyncio.fixture()
async def browser():
    async with async_playwright() as playwright:
        browser_variable = await launch_browser(headless=True, playwright=playwright)
        try:
            yield browser_variable
        finally:
            await close_browser(browser=browser_variable)

@pytest_asyncio.fixture()
async def context(browser : browser):
    context_variable = await create_browser_context(browser=browser)
    try:
        yield context_variable
    finally:
        await close_browser_context(context=context_variable)

@pytest_asyncio.fixture()
async def page(context : context):
    page_variable = await create_new_page(context=context, default_timeout=10000)
    try:
        yield page_variable
    finally:
        await close_page(page=page_variable)