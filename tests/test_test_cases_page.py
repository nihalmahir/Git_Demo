import re 
from playwright.sync_api import Page , expect

#assert that the url contains test_cases (method 1)
def test_url_contains_test_cases(page : Page):
    page.goto("https://automationexercise.com", wait_until="domcontentloaded")
    page.get_by_role("link", name=" Test Cases").click()
    expect(page).to_have_url("https://automationexercise.com/test_cases")
    
#assert that the page contains test cases heading (method 2)
def test_address_contains_test_cases_heading (page : Page):
    page.goto("https://automationexercise.com", wait_until="domcontentloaded")
    page.get_by_role("link", name=" Test Cases").click()
    expect(page.locator("b")).to_contain_text("Test Cases")
    
#assert that the url contains the word test_cases (method 3 , uses re )    
def test_url_contains_test_cases_2(page : Page):
    # 1. Go to the home page
    page.goto("https://automationexercise.com", wait_until="domcontentloaded")
    
    # 2. Click the Test Cases button
    page.get_by_role("link", name=" Test Cases").click()
    
    # 3. Check that the URL contains test_cases
    expect(page).to_have_url(re.compile(r".*test_cases.*"))