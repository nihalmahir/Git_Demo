from playwright.sync_api import Page, expect
def test_search_product(page : Page):
    
    # 1 :Assert the title of the page (TITLE check 1)
    page.goto("https://automationexercise.com", wait_until="domcontentloaded")
    assert "Automation Exercise" in page.title()
    
    # 2 : Click the product link (ROLE locator)
    page.get_by_role("link", name=" Products").click()

    # 3 : Check the "All Products" heading (Heading check 1)
    expect(page.get_by_role("heading", name="All Products")).to_be_visible()
    
    # 4 : Type in the search box (PLACEHOLDER locator)
    page.get_by_placeholder("Search Product").fill("Blue Top")
    
    # 5 : Click the search button (CSS locator)
    page.locator("#submit_search").click()
    
    # 6 : Check the  "Searched Products" heading (Heading check 2)
    expect(page.get_by_role("heading", name="Searched Products")).to_be_visible()
    
    # 7 : Check that Blue Top is in the results (Result check 1)
    expect(page.locator("div").filter(has_text="Rs. 500 Blue Top Add to cart").nth(4)).to_contain_text("Blue Top")

    