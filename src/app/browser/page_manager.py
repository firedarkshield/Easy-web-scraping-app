from typing import Literal
from playwright.async_api import BrowserContext, Page, TimeoutError as PlaywrightTimeoutError, Locator, Error
from app.core.exception import TimeoutPageError, LocatorNotFoundError, GlobalPageError, NoGoodUrlResponse, PageOrElementIsUndefined

# --------------- Essential ---------------
async def create_new_page(context : BrowserContext, base_url : str | None = None, default_timeout : int | None = None) -> Page:
    page = await context.new_page()

    if default_timeout is not None:
        page.set_default_timeout(default_timeout)
    if base_url:
        await page_go_to(page=page, url=base_url)

    return page

async def close_page(page : Page):
    await page.close()

async def page_go_to(page : Page, url : str, timeout : int = 30000, wait_for : str = None) -> None:
    try:
        response = await page.goto(url=url, timeout=timeout, wait_until=wait_for)

        if response is not None and not response.ok:
            raise NoGoodUrlResponse(f"{url} doesn't give a good response\nError code : {response.status}")
    except PlaywrightTimeoutError:
        raise TimeoutPageError()
    except Error as e:
        raise GlobalPageError(f"Error during oppening url\nUrl : {url}\nError : {e}") from e

# --------------- Get By ---------------
def get_by_id(page : Page, id : str) -> Locator:
    try:
        locator = page.locator(selector=f"#{id}")
        return locator
    except Exception as e:
        raise GlobalPageError("Error when getting by id") from e

def get_by_class(page : Page, css_class : list[str], tag : str = "") -> Locator:
    try:
        selector = tag
        for c in css_class:
            selector = selector + f".{c}"
        locator = page.locator(selector=selector)
        return locator
    except Exception as e:
        raise GlobalPageError("Error when getting by class") from e

def get_by_role(page : Page, role : str, name : str | None = None) -> Locator:
    try:
        locator = page.get_by_role(role=role, name=name)
        return locator
    except Exception as e:
        raise GlobalPageError("Error when getting by role") from e
    
def get_by_text(page : Page, text : str, is_exact : bool = True) -> Locator:
    try:
        locator = page.get_by_text(text=text, exact=is_exact)
        return locator
    except Exception as e:
        raise GlobalPageError("Error when getting by text")  from e

def get_by_selector(page : Page, selector : str) -> Locator:
    try:
        return page.locator(selector=selector)
    except Exception as e:
        raise GlobalPageError("Error when getting by selector")  from e

def get_in_other_element(element : Locator, get_by : Literal["text", "role", "class", "id"], value : str | list[str], tag : str | None) -> Locator:
    try:
        if get_by == "class":
            selector = tag or ""
            for c in value:
                selector = selector + f".{c}"
            locator = element.locator(selector_or_locator=selector)

        elif get_by == "id":
            locator = element.locator(selector_or_locator=f"#{value}")

        elif get_by == "role":
            locator = element.get_by_role(role=value)

        elif get_by == "text":
            locator = element.get_by_text(text=value)

        return locator
    except Exception as e:
        raise GlobalPageError("Error when getting in element") from e

# --------------- Get ---------------
async def get_page_metadata(page : Page) -> dict:
    return {
        "title" : await page.title(),
        "url" : page.url
    }

async def get_element_text(element : Locator) -> str:
    try:
        return await element.text_content()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when get text from element")

async def get_element_attribute(element : Locator, attribute : str) -> str | None:
    try:
        return await element.get_attribute(name=attribute)
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when get attribute form element")

async def get_link(page : Page | None = None, element : Locator | None = None) -> list :
    try:
        if not page and not element:
            raise PageOrElementIsUndefined("Page and element are undefined")
        locator = page.get_by_role("link") if page else element.get_by_role("link")
        links = []
        for linkLocator in await locator.all():
            link = await linkLocator.evaluate("el => el.href") # On transforme le lien adresse https si ce n'étais pas le cas : contact/ --> https://test.com/contact/
            text = await get_element_text(element=linkLocator)
            links.append({"text" : text, "url" : link})
        return links
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when get link")

async def get_all_elements(element : Locator) -> list[Locator]:
    return await element.all()

async def get_elements_count(element : Locator) -> int:
    return await element.count()

async def get_nth_element(element : Locator, index : int) -> Locator:
    try:
        return element.nth(index=index)
    except Exception as e:
        raise GlobalPageError(f"Error when getting element n°{index}")

async def get_all_texts(element : Locator) -> list[str]:
    try:
        return await element.all_text_contents()
    except PlaywrightTimeoutError:
        raise GlobalPageError("Timeout error during html")

async def get_page_html(page : Page) -> str:
    try:
        return await page.content()
    except PlaywrightTimeoutError:
        raise GlobalPageError("Timeout error during html")


# --------------- Global ---------------
async def wait_for_event(page : Page, event : str) -> None:
    try:
        await page.wait_for_event(event=event)
    except PlaywrightTimeoutError:
        raise TimeoutPageError(f"Timeout error when waiting for event : {event}")

async def reload_page(page : Page, event : str | None = None) -> None:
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

async def select_option(element : Locator, select_value : str) -> None:
    try:
        await element.select_option(value=select_value)
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when selecting option")
    except Exception as e:
        raise GlobalPageError("Error when selecting option") from e

async def take_screenshot(page : Page, path : str) -> None:
    try:
        await page.screenshot(path=path)
    except Exception as e:
        raise GlobalPageError("Error when taking a screenshot of the page")

async def hover_element(element : Locator) -> None:
    try:
        await element.hover()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when hover element")
    except Exception as e:
        raise GlobalPageError("Error when hober element") from e

async def wait_for_element(element : Locator, state : str) -> None:
    try:
        await element.wait_for(state=state)
    except Exception as e:
        raise GlobalPageError("Error when waiting element")

# --------------- Condition ---------------
async def is_element_visible(element : Locator) -> bool:
    try:
        return await element.is_visible()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when checking if element is visible")

async def is_element_enabled(element : Locator) -> bool:
    try:
        return await element.is_enabled()
    except PlaywrightTimeoutError:
        raise TimeoutPageError("Timeout error when checking if element is enabled")

