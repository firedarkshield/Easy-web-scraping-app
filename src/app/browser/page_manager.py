from playwright.async_api import BrowserContext, Page, TimeoutError as PlaywrightTimeoutError, Locator, Error
from app.core.exception import TimeoutPageError, LocatorNotFind, GlobalPageError, NoGoodUrlResponse

async def create_new_page(context : BrowserContext, baseUrl : str = None) -> Page:
    page = await context.new_page()
    if baseUrl:
        page_go_to(page=page, url=baseUrl)

    return page

async def close_page(page : Page):
    page.close()

async def page_go_to(page : Page, url : str, timeout : int = 30, wait_for : str = None) -> None:
    try:
        response = await page.goto(url=url, timeout=timeout)
        if wait_for:
            await page.wait_for_event(event=wait_for, timeout=timeout)

        if response.status and not response.ok:
            raise NoGoodUrlResponse(f"{url} doesn't give a good response\nError code : {response.status}")
    except PlaywrightTimeoutError:
        raise TimeoutPageError()
    except Error as e:
        raise GlobalPageError(f"Error during oppening url\nUrl : {url}\nError : {e}")

async def get_by_id(page : Page, id : str) -> Locator:
    return page.locator(selector=f"#{id}")

async def get_by_class(page : Page, CSSclass : list, elementRole : str = "") -> Locator:
    selector = elementRole
    for c in CSSclass:
        selector = selector + f".{CSSclass}"
    return page.locator(selector=selector)

async def get_by_role(page : Page, role : str, name : str) -> Locator:
    return page.get_by_role(role=role, name=name)
