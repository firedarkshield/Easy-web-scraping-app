import pytest
import os
from playwright.async_api import Page
from app.browser.page_manager import (
    page_go_to,
    get_by_id,
    get_by_class,
    get_by_role,
    get_by_selector,
    get_by_text,
    get_in_other_element,
    get_page_metadata,
    get_element_text,
    get_element_attribute,
    get_link,
    get_all_elements,
    get_elements_count,
    get_nth_element,
    get_all_texts,
    get_page_html,
    navigate_in_history,
    click_on_element,
    fill_element,
    select_option,
    take_screenshot,
)

# --------------- Essential ---------------
@pytest.mark.asyncio
async def test_page_go_to(page : Page):
    url = "https://regex101.com/"
    await page_go_to(page=page, url=url)

    assert page.url == url

# --------------- Get By ---------------
page_content = """
    <div id="div">
        <h2 class="title">TestSelector</h2>
    </div>
    <p class="test">Test1</p>
    <p class="test" id="test_id">Test2</p>
    <p class="test">Test3</p>
"""

@pytest.mark.asyncio
async def test_get_by_id(page : Page):
    await page.set_content(html=page_content)
    locator = get_by_id(page=page, id="test_id")
    assert await locator.text_content() == "Test2"

@pytest.mark.asyncio
async def test_get_by_class(page : Page):
    await page.set_content(html=page_content)
    locator = get_by_class(page=page, css_class=["test"], tag="p")
    assert await locator.all_text_contents() == ["Test1", "Test2", "Test3"]

@pytest.mark.asyncio
async def test_get_by_role(page : Page):
    await page.set_content(html=page_content)
    locator = get_by_role(page=page, role="paragraph", name=None)
    assert await locator.all_text_contents() == ["Test1", "Test2", "Test3"]

@pytest.mark.asyncio
async def test_get_by_selector(page : Page):
    await page.set_content(page_content)
    locator = get_by_selector(page=page, selector="h2.title")
    assert await locator.text_content() == "TestSelector"

@pytest.mark.asyncio
async def test_get_by_text(page : Page):
    await page.set_content(page_content)
    locator = get_by_text(page=page, text="Test1", is_exact=True)
    assert await locator.text_content() == "Test1"

@pytest.mark.asyncio
async def test_get_in_other_element(page : Page):
    await page.set_content(page_content)
    element = get_by_id(page=page, id="div")
    locator = get_in_other_element(element=element, get_by="class", value=["title"], tag=None)
    assert await locator.text_content() == "TestSelector"

# --------------- GET ---------------
url = "https://books.toscrape.com/index.html"
book_url = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

@pytest.mark.asyncio
async def test_get_page_metadata(page : Page):
    await page.goto(url=url)
    result = await get_page_metadata(page=page)
    assert result["title"] == "All products | Books to Scrape - Sandbox" and result["url"] == url

@pytest.mark.asyncio
async def test_get_element_text(page : Page):
    await page.goto(url=url)
    element = get_by_text(page=page, text="A Light in the ...", is_exact=True)
    result = await get_element_text(element=element)
    assert result == "A Light in the ..."

@pytest.mark.asyncio
async def test_get_element_attribute(page : Page):
    await page.goto(url=url)
    element = get_by_text(page=page, text="A Light in the ...", is_exact=True)
    result = await get_element_attribute(element=element, attribute="title")
    assert result == "A Light in the Attic"

@pytest.mark.asyncio
async def test_get_link(page : Page):
    await page.goto(url=book_url)
    element = get_by_class(page=page, css_class=["breadcrumb"], tag="ul")
    print(await element.count())
    result = await get_link(element=element)
    assert result == [
        {
            "text" : "Home",
            "url" : "https://books.toscrape.com/index.html"
        },
        {
            "text" : "Books",
            "url" : "https://books.toscrape.com/catalogue/category/books_1/index.html"
        },
        {
            "text" : "Poetry",
            "url" : "https://books.toscrape.com/catalogue/category/books/poetry_23/index.html"
        }
    ]

@pytest.mark.asyncio
async def test_get_all_element(page : Page):
    await page.goto(url=book_url)
    element = get_by_class(page=page, css_class=["breadcrumb"], tag="ul")
    locator = await get_all_elements(element=element)
    first_element = element.nth(0)
    assert await get_link(element=locator[0]) == await get_link(element=first_element)

@pytest.mark.asyncio
async def test_get_element_count(page : Page):
    await page.goto(url=url)
    element = get_by_class(page=page, css_class=["breadcrumb"], tag="ul")
    count = await get_elements_count(element=element)
    assert count == await element.count()

@pytest.mark.asyncio
async def test_get_nth_element(page : Page):
    await page.goto(url=book_url)
    element = get_by_class(page=page, css_class=["breadcrumb"], tag="ul")
    locator = await get_nth_element(element=element, index=0)
    first_element = element.nth(0)
    print(await element.count())
    print(await get_link(element=locator))
    assert await get_link(element=locator) == await get_link(element=first_element)

@pytest.mark.asyncio
async def test_get_all_texts(page : Page):
    await page.goto(url=book_url)
    element = get_by_class(page=page, css_class=["breadcrumb"], tag="ul")
    texts = await get_all_texts(element=element)
    assert texts == await element.all_text_contents()

@pytest.mark.asyncio
async def test_get_page_html(page : Page):
    await page.goto(url=url)
    assert await get_page_html(page=page) == await page.content()

# --------------- Global ---------------

@pytest.mark.asyncio
async def test_navigate_in_history(page : Page):
    await page.goto(url=url)
    await page.goto(url=book_url)
    await navigate_in_history(page=page, direction="backward")
    assert page.url == url
    await navigate_in_history(page=page, direction="forward")
    assert page.url == book_url

@pytest.mark.asyncio
async def test_click_on_element(page : Page):
    await page.goto(url=book_url)
    element = get_by_class(page=page, css_class=["breadcrumb"], tag="ul").nth(0).get_by_text("Home")
    await click_on_element(element=element)
    assert page.url == url

@pytest.mark.asyncio
async def test_fill_element(page : Page):
    await page.set_content("""
        <input id="test"/>
    """)
    element = get_by_id(page=page, id="test")
    await fill_element(element=element, value="Test")
    assert await element.input_value() == "Test"

@pytest.mark.asyncio
async def test_screenshot(page : Page):
    await page.goto(url=url)
    parent_folder = os.path.dirname(os.path.abspath(__file__))
    output_folder = os.path.join(parent_folder, "output")
    path = os.path.join(output_folder, "test.png")
    
    await take_screenshot(page=page, path=path)
    assert os.path.isfile(path=path)
    os.remove(path=path)

@pytest.mark.asyncio
async def test_select_option(page : Page):
    await page.set_content("""
        <select id="list">
            <option value="t1">Test1</option>
            <option value="t2">Test2</option>
            <option value="t3">Test3</option>
        </select>
    """)
    element=get_by_id(page=page, id="list")
    await select_option(element=element, select_value="t2")
    assert await element.input_value() == "t2"