from multiprocessing import context
import re

from playwright.sync_api import Page, Browser, expect
import time

# ==========================================================
# HELPER FUNCTION
# ==========================================================

def create_account(page: Page):
    email = f"user_{int(time.time())}@test.com"
    password = "Password123!"
    
    page.goto("https://automationexercise.com/")
    page.get_by_role("link", name="Signup / Login").click()
    
    page.locator("[data-qa='signup-name']").fill("John Doe")
    page.locator("[data-qa='signup-email']").fill(email)
    page.locator("[data-qa='signup-button']").click()

 
    expect(page.get_by_text("Enter Account Information")).to_be_visible()

    page.check("#id_gender1")
    page.fill("#password", password)
    page.select_option("#days", "1")
    page.select_option("#months", label="January")
    page.select_option("#years", "1990")
    page.check("#newsletter")
    page.check("#optin")
    page.fill("#first_name", "John")
    page.fill("#last_name", "Doe")
    page.fill("#company", "Playwright Inc")
    page.fill("#address1", "123 Main Street")
    page.fill("#address2", "Suite 100")
    page.select_option("#country", label="United States")
    page.fill("#state", "New York")
    page.fill("#city", "New York")
    page.fill("#zipcode", "10001")
    page.fill("#mobile_number", "1234567890")
    page.locator("[data-qa='create-account']").click()

    expect(page.get_by_text("Account Created!")).to_be_visible()

    page.locator(
        "[data-qa='continue-button']"
    ).click()

    return email, password

def block_ads(page: Page):
    # Block requests to common advertising networks
    page.route(
        re.compile(
            r"googleads|doubleclick\.net|googlesyndication\.com|"
            r"adservice\.google\.com|googletagservices\.com",
            re.IGNORECASE
        ),
        lambda route: route.abort()
    )


# ==========================================================
# TEST CASE 01 : REGISTER USER
# ==========================================================

def test_register_user(page: Page):
    create_account(page)
    expect(page.get_by_text("Logged in as")).to_be_visible()
    
    page.get_by_role("link",name="Delete Account").click()
    expect(page.get_by_text("Account Deleted!")).to_be_visible()
    

# ==========================================================
# TEST CASE 02 : LOGIN USER WITH CORRECT EMAIL AND PASSWORD
# ==========================================================

def test_login_user_with_correct_email_and_password( page: Page, browser: Browser ):
    # Setup - create account
    email, password = create_account(page)
    expect(page.get_by_text("Logged in as")).to_be_visible()

    # End session
    page.context.close()

    # Fresh browser session
    context = browser.new_context()
    page = context.new_page()
    
    # Step 1 & 2
    page.goto("https://automationexercise.com/")
    
    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role( "link", name="Signup / Login").click()

    # Step 5
    expect( page.get_by_text("Login to your account")).to_be_visible()

    # Step 6
    page.locator("[data-qa='login-email']").fill(email)
    page.locator("[data-qa='login-password']").fill(password)

    # Step 7
    page.locator("[data-qa='login-button']").click()

    # Step 8
    expect(page.get_by_text("Logged in as")).to_be_visible()
    
    # Step 9
    page.get_by_role("link",name="Delete Account").click()

    # Step 10
    expect(page.get_by_text("Account Deleted!")).to_be_visible()
    context.close()

# ==========================================================
# TEST CASE 03 : LOGIN USER WITH INCORRECT EMAIL AND PASSWORD
# ==========================================================

def test_login_user_with_incorrect_email_and_password(page: Page):
    # Step 1 & 2
    page.goto("https://automationexercise.com/")
 
    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("link",name="Signup / Login").click()

    # Step 5
    expect(page.get_by_text("Login to your account")).to_be_visible()

    # Step 6
    page.locator("[data-qa='login-email']").fill("fake@test.com")
    page.locator("[data-qa='login-password']").fill("WrongPassword123")

    # Step 7
    page.locator("[data-qa='login-button']").click()

    # Step 8
    expect(page.get_by_text("Your email or password is incorrect!")).to_be_visible()

# ==========================================================
# TEST CASE 04 : LOGOUT USER
# ==========================================================

def test_logout_user(page: Page): 
    # Setup - create account
    email, password = create_account(page)
    expect(page.get_by_text("Logged in as")).to_be_visible()
    
    # Step 1
    page.get_by_role("link",name="Logout").click()

    # Step 2
    expect(
        page.get_by_text("Login to your account")).to_be_visible()

    # Cleanup - login again
    page.locator("[data-qa='login-email']").fill(email)
    page.locator("[data-qa='login-password']").fill(password)

    page.locator("[data-qa='login-button']").click()
    page.get_by_role("link",name="Delete Account").click()
    expect(page.get_by_text("Account Deleted!")).to_be_visible()
    
# ==========================================================
# TEST CASE 05 : REGISTER USER WITH EXISTING EMAIL
# ==========================================================

def test_register_user_with_existing_email(page: Page, browser: Browser):
    # Setup - create an account
    email, password = create_account(page)
    
    # End session
    page.context.close()
    
    # Fresh browser session
    context = browser.new_context()
    page = context.new_page()

    # Step 1 & 2
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("link", name="Signup / Login").click()

    # Step 5
    expect(page.get_by_text("New User Signup!")).to_be_visible()

    # Step 6
    page.locator("[data-qa='signup-name']").fill("Jane Doe")
    page.locator("[data-qa='signup-email']").fill(email)

    # Step 7
    page.locator("[data-qa='signup-button']").click()

    # Step 8
    expect(
        page.get_by_text("Email Address already exist!")
    ).to_be_visible()

    # Cleanup - delete the account
    page.locator("[data-qa='login-email']").fill(email)
    page.locator("[data-qa='login-password']").fill(password)
    page.locator("[data-qa='login-button']").click()

    expect(page.get_by_text("Logged in as")).to_be_visible()
    page.get_by_role("link", name="Delete Account").click()
    expect(page.get_by_text("Account Deleted!")).to_be_visible()
    expect(page.get_by_text("Account Deleted!")).to_be_visible()
    
    context.close()
    
# ==========================================================
# TEST CASE 06 : CONTACT US FORM
# ==========================================================

def test_contact_us_form(page: Page):
    # Step 1 & 2
    page.goto(
        "https://automationexercise.com/",
        wait_until="domcontentloaded"
    )

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("link", name="Contact Us").click()

    # Step 5
    expect(page.get_by_text("GET IN TOUCH")).to_be_visible()

    # Step 6
    page.locator("[data-qa='name']").fill("John Doe")
    page.locator("[data-qa='email']").fill("john@test.com")
    page.locator("[data-qa='subject']").fill("Testing Contact Form")
    page.locator("[data-qa='message']").fill(
        "This is a test message submitted using Playwright."
    )

    # Step 7 - Upload file
    page.locator("[name='upload_file']").set_input_files({
        "name": "test_upload.txt",
        "mimeType": "text/plain",
        "buffer": b"This is a test upload file."
    })

    # Step 8 & 9 - Submit and accept alert
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("[data-qa='submit-button']").click()

    # Step 10 - Verify Contact Us success message
    expect(
        page.locator("#contact-page").get_by_text(
            "Success! Your details have been submitted successfully."
        )
    ).to_be_visible()

    # Click the green Home button
    page.locator("a.btn.btn-success[href='/']").click()
    
    ad_close_button = page.frame_locator("iframe[name=\"aswift_2\"]").get_by_role("button", name="Close ad")

    if ad_close_button.is_visible():
        ad_close_button.click()

    # Step 12 - Verify homepage
    expect(page).to_have_url("https://automationexercise.com/")
    expect(page).to_have_title("Automation Exercise")

# ==========================================================
# TEST CASE 07 : VERIFY TEST CASES PAGE
# ==========================================================

def test_verify_test_cases_page(page: Page):
    # Step 1 & 2
    block_ads(page)
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("button", name="Test Cases").click()

    # Step 5
    expect(page).to_have_url(re.compile(r".*test_cases.*"))
    expect(page.locator("b")).to_be_visible()
    
    
# ==========================================================
# TEST CASE 08 : VERIFY ALL PRODUCTS AND PRODUCT DETAIL PAGE
# ==========================================================

def test_verify_all_products_and_product_detail_page(page: Page):
    # Step 1 & 2
    block_ads(page)
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("link", name="Products").click()

    # Step 5
    expect(page).to_have_url(re.compile(r".*/products"))

    # Step 6
    expect(page.get_by_text("All Products", exact=True)).to_be_visible()

    products = page.locator(".features_items .product-image-wrapper")
    expect(products.first).to_be_visible()

    # Step 7 - Click View Product of the first product
    products.first.get_by_role("link", name="View Product").click()

    # Step 8
    expect(page).to_have_url(re.compile(r".*/product_details/.*"))

    # Step 9 - Verify product details
    expect(page.locator(".product-information h2")).to_be_visible()
    expect(page.locator(".product-information p").filter(has_text="Category:")).to_be_visible()
    expect(page.locator(".product-information span span")).to_be_visible()
    expect(page.locator(".product-information p").filter(has_text="Availability:")).to_be_visible()
    expect(page.locator(".product-information p").filter(has_text="Condition:")).to_be_visible()
    expect(page.locator(".product-information p").filter(has_text="Brand:")).to_be_visible()
    
# ==========================================================
# TEST CASE 09 : SEARCH PRODUCT
# ==========================================================

def test_search_product(page: Page):
    # Step 1 & 2
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("link", name="Products").click()

    # Step 5
    expect(page).to_have_url(re.compile(r".*/products"))
    expect(page.get_by_text("All Products", exact=True)).to_be_visible()

    # Step 6 - Search for a product
    page.locator("#search_product").fill("Blue Top")
    page.locator("#submit_search").click()

    # Step 7
    expect(page.get_by_text("Searched Products", exact=True)).to_be_visible()

    # Step 8 - Verify matching products are visible
    search_results = page.locator(".features_items .product-image-wrapper")

    expect(search_results.first).to_be_visible()
    expect(search_results.filter(has_text="Blue Top").first).to_be_visible()

# ==========================================================
# TEST CASE 10 : VERIFY SUBSCRIPTION IN HOME PAGE
# ==========================================================

def test_verify_subscription_in_home_page(page: Page):
    # Step 1 & 2
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4 - Scroll down to footer
    footer = page.locator("#footer")
    footer.scroll_into_view_if_needed()

    # Step 5
    expect(page.get_by_text("Subscription", exact=True)).to_be_visible()

    # Step 6 - Enter email and subscribe
    email = f"qatest_{int(time.time())}@example.com"

    page.locator("#susbscribe_email").fill(email)
    page.locator("#subscribe").click()

    # Step 7
    expect(
        page.get_by_text(
            "You have been successfully subscribed!",
            exact=True
        )
    ).to_be_visible()


# ==========================================================
# TEST CASE 11 : VERIFY SUBSCRIPTION IN CART PAGE
# ==========================================================

def test_verify_subscription_in_cart_page(page: Page):
    # Step 1 & 2
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4 - Navigate to Cart
    page.get_by_role("link", name="Cart").click()

    # Step 5 - Scroll down to footer
    footer = page.locator("#footer")
    footer.scroll_into_view_if_needed()

    # Step 6
    expect(page.get_by_text("Subscription", exact=True)).to_be_visible()

    # Step 7 - Enter email and subscribe
    email = f"qatest_{int(time.time())}@example.com"

    page.locator("#susbscribe_email").fill(email)
    page.locator("#subscribe").click()

    # Step 8
    expect(
        page.get_by_text(
            "You have been successfully subscribed!",
            exact=True
        )
    ).to_be_visible()


# ==========================================================
# TEST CASE 12 : ADD PRODUCTS IN CART
# ==========================================================

def test_add_products_in_cart(page: Page):

    # Step 1 & 2
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4
    page.get_by_role("link", name="Products").click()

    # Verify Products page
    expect(page).to_have_url(re.compile(r".*/products"))

    products = page.locator(".features_items .product-image-wrapper")

    # Step 5 - Hover over first product and click Add to cart
    first_product = products.nth(0)
    first_product.locator(".productinfo").get_by_role(
    "link", name="Add to cart"
).click()

    # Step 6 - Continue Shopping
    page.get_by_role("button", name="Continue Shopping").click()

    # Step 7 - Hover over second product and click Add to cart
    second_product = products.nth(1)
    second_product.hover()
    second_product.locator(".product-overlay").get_by_role(
        "link", name="Add to cart"
        ).click()

    # Step 8 - View Cart
    page.get_by_role("link", name="View Cart").click()

    # Step 9 - Verify both products are added to Cart
    cart_rows = page.locator("#cart_info_table tbody tr")

    expect(cart_rows).to_have_count(2)

    # Step 10 - Verify prices, quantities and total prices
    for row in cart_rows:

        price = row.locator(".cart_price p")
        quantity = row.locator(".cart_quantity button")
        total = row.locator(".cart_total p")

        expect(price).to_be_visible()
        expect(quantity).to_have_text("1")
        expect(total).to_be_visible()

        price_amount = int(re.search(r"\d+", price.inner_text()).group())
        quantity_amount = int(quantity.inner_text())
        total_amount = int(re.search(r"\d+", total.inner_text()).group())

        assert total_amount == price_amount * quantity_amount


# ==========================================================
# TEST CASE 13 : VERIFY PRODUCT QUANTITY IN CART
# ==========================================================

def test_verify_product_quantity_in_cart(page: Page):
    # Step 1 & 2
    page.goto("https://automationexercise.com/")

    # Step 3
    expect(page).to_have_title("Automation Exercise")

    # Step 4 - Click View Product for the first product
    page.locator(".features_items .product-image-wrapper").first.get_by_role(
        "link", name="View Product"
    ).click()

    # Step 5 - Verify product detail page is opened
    expect(page).to_have_url(re.compile(r".*/product_details/.*"))
    expect(page.locator(".product-information h2")).to_be_visible()

    # Step 6 - Increase quantity to 4
    quantity = page.locator("#quantity")
    quantity.fill("4")

    # Step 7 - Click Add to cart
    page.get_by_role("button", name="Add to cart").click()

    # Step 8 - Click View Cart
    page.get_by_role("link", name="View Cart").click()

    # Step 9 - Verify product is displayed with exact quantity
    cart_row = page.locator("#cart_info_table tbody tr")

    expect(cart_row).to_be_visible()
    expect(cart_row.locator(".cart_quantity button")).to_have_text("4")
