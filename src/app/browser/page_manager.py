from typing import Literal
from playwright.async_api import BrowserContext, Page, TimeoutError as PlaywrightTimeoutError, Locator, Error
from app.core.exception import TimeoutPageError, LocatorNotFoundError, GlobalPageError, NoGoodUrlResponse, PageOrElementIsUndefined

async def create_new_page(context : BrowserContext, base_url : str | None = None, default_timeout : int | None = None) -> Page:
    page = await context.new_page()
    if base_url:
        await page_go_to(page=page, url=base_url)

    if default_timeout:
        page.set_default_timeout(default_timeout)

    return page

async def close_page(page : Page):
    await page.close()

async def page_go_to(page : Page, url : str, timeout : int = 30000, wait_for : str = None) -> None:
    try:
        response = await page.goto(url=url, timeout=timeout, wait_until=wait_for)

        if not response or (response.status and not response.ok):
            raise NoGoodUrlResponse(f"{url} doesn't give a good response\nError code : {response.status}")
    except PlaywrightTimeoutError:
        raise TimeoutPageError()
    except Error as e:
        raise GlobalPageError(f"Error during oppening url\nUrl : {url}\nError : {e}") from e

def checkLocator(locator : Locator) -> None:
    length = len(locator.all())
    if length == 0:
        raise LocatorNotFoundError()
    
def get_by_id(page : Page, id : str) -> Locator:
    try:
        locator = page.locator(selector=f"#{id}")
        checkLocator(locator=locator)
        return locator
    except LocatorNotFoundError:
        raise

def get_by_class(page : Page, css_class : list[str], tag : str = "") -> Locator:
    try:
        selector = tag
        for c in css_class:
            selector = selector + f".{c}"
        locator = page.locator(selector=selector)
        checkLocator(locator=locator)
        return locator
    except LocatorNotFoundError:
        raise

def get_by_role(page : Page, role : str, name : str) -> Locator:
    try:
        locator = page.get_by_role(role=role, name=name)
        checkLocator(locator=locator)
        return locator
    except LocatorNotFoundError:
        raise

def get_by_text(page : Page, text : str, is_exact : bool = True) -> Locator:
    try:
        locator = page.get_by_text(text=text, exact=is_exact)
        checkLocator(locator=locator)
        return locator
    except LocatorNotFoundError:
        raise

def get_in_other_element(element : Locator, get_by : Literal["text", "role", "class", "id"], value : str | list[str], tag : str | None) -> Locator:
    try:
        if get_by == "class":
            selector = tag
            for c in value:
                selector = selector + f".{c}"
            locator = element.locator(selector=selector)

        elif get_by == "id":
            locator = element.locator(selector=f"#{id}")

        elif get_by == "role":
            locator == element.get_by_role(role=value)

        elif get_by == "text":
            locator = element.get_by_text(text=value)

        checkLocator(locator=locator)
        return locator
    except LocatorNotFoundError:
        raise

def get_page_metadata(page : Page) -> dict:
    return {
        "title" : page.title(),
        "url" : page.url()
    }

async def get_element_text(element : Locator) -> str:
    try:
        return await element.text_content()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when get text from element")

async def get_element_attribute(element : Locator, attribute : str) -> str:
    try:
        return element.get_attribute(attribute=attribute)
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when get attribute form element")

async def get_link(page : Page | None, element : Locator | None) -> dict :
    try:
        if not page and not element:
            raise PageOrElementIsUndefined("Page and element are undefined")
        locator = page.get_by_role("link") if page else element.get_by_role("link")
        links = {}
        for linkLocator in locator.all():
            link = linkLocator.evaluate("el => el.href") # On transforme le lien adresse https si ce n'étais pas le cas : contact/ --> https://test.com/contact/
            text = get_element_text(element=linkLocator)
            if not link:
                try:
                    linkLocator.click()
                    link = locator.page.url
                except Exception as e:
                    text = "error_link"
                    link = e
            links[text] = link
        return links
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when get link")

async def wait_for_element(page : Page, event : str) -> None:
    try:
        await page.wait_for_event(event=event)
    except PlaywrightTimeoutError:
        raise TimeoutPageError(f"Timeout error when waiting for event : {event}")

async def reload_page(page : Page, event : str | None) -> None:
    try:
        await page.reload(wait_until=event)
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when reloading the page")

async def navigate_in_history(page : Page, direction : Literal["forward", "backward"], event : str | None = None) -> None:
    if direction == "forward":
        await page.go_forward(wait_until=event)
    elif direction == "backward":
        await page.go_back(wait_until=event)

async def click_on_element(element : Locator) -> None:
    try:
        await element.click()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error on click")

async def fill_element(element : Locator, value : str) -> None:
    try: 
        await element.fill(value=value)
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when filling element")

async def press_key(page : Page, key : str) -> None:
    try:
        keyboard = page.keyboard
        await keyboard.press(key=key)
    except Exception as e:
        raise GlobalPageError(f"Error during pressing the key : {key}") from e

async def go_to_element(element : Locator) -> None:
    try:
        await element.scroll_into_view_if_needed()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when go to the element")
    except Exception as e:
        raise GlobalPageError("Error when scrolling to an element") from e
