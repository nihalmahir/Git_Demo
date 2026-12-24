# tests/test_all_26_cases.py
# Run with: pytest -v
# This file uses Playwright's built-in "page" fixture and the synchronous API.

import re  # Used for flexible title and heading checks.
import uuid  # Creates unique emails so tests can run repeatedly.
from pathlib import Path  # Builds a path for the contact-form upload.

import pytest  # Provides the pytest test runner.
from playwright.sync_api import Page, expect  # Provides browser actions and assertions.


BASE_URL = "https://www.automationexercise.com/"  # Website used by all tests.
UPLOAD_FILE = Path(__file__).parent / "test_upload.txt"  # Small file for the upload test.


def unique_email():
    # Return a new email address for each test run.
    return f"qa_{uuid.uuid4().hex[:10]}@example.com"


def open_home(page: Page):
    # Open the home page without waiting for every image and ad to finish.
    page.goto(BASE_URL, wait_until="domcontentloaded")
    # Check that the home page loaded.
    expect(page).to_have_title(re.compile("Automation Exercise"))


def open_login(page: Page):
    # Open the header's Signup / Login page, not the checkout Register / Login link.
    page.get_by_role("link", name="Signup / Login").click()
    # Check that the login form is visible.
    expect(page.get_by_text("Login to your account", exact=False)).to_be_visible()


def register_user(page: Page):
    # Create account details that are unique to this test.
    user = {
        "name": "QA Test User",
        "email": unique_email(),
        "password": "TestPass123!",
        "first": "QA",
        "last": "Tester",
        "address": "100 Test Street",
        "state": "New York",
        "city": "New York",
        "zip": "10001",
        "mobile": "2125550100",
    }
    # Open the registration page.
    open_login(page)
    # Check the new-user form.
    expect(page.get_by_text("New User Signup!", exact=False)).to_be_visible()
    # Enter the new user's name.
    page.locator("[data-qa='signup-name']").fill(user["name"])
    # Enter the unique email address.
    page.locator("[data-qa='signup-email']").fill(user["email"])
    # Submit the signup form.
    page.locator("[data-qa='signup-button']").click()
    # Check that the account-information form opened.
    expect(page.get_by_text("ENTER ACCOUNT INFORMATION", exact=False)).to_be_visible()
    # Select a title.
    page.locator("#id_gender1").check()
    # Enter the password.
    page.locator("#password").fill(user["password"])
    # Select a date of birth.
    page.locator("#days").select_option("10")
    page.locator("#months").select_option("5")
    page.locator("#years").select_option("1995")
    # Select the optional newsletter checkboxes.
    page.locator("#newsletter").check()
    page.locator("#optin").check()
    # Enter the address information.
    page.locator("#first_name").fill(user["first"])
    page.locator("#last_name").fill(user["last"])
    page.locator("#company").fill("QA Company")
    page.locator("#address1").fill(user["address"])
    page.locator("#address2").fill("Apt 2")
    page.locator("#country").select_option(label="United States")
    page.locator("#state").fill(user["state"])
    page.locator("#city").fill(user["city"])
    page.locator("#zipcode").fill(user["zip"])
    page.locator("#mobile_number").fill(user["mobile"])
    # Create the account.
    page.locator("[data-qa='create-account']").click()
    # Confirm that account creation succeeded.
    expect(page.get_by_text("ACCOUNT CREATED!", exact=False)).to_be_visible()
    # Continue to the logged-in home page.
    page.get_by_role("link", name="Continue").click()
    # Confirm the logged-in state.
    expect(page.get_by_text("Logged in as", exact=False)).to_be_visible()
    # Return the credentials and address for this test to use.
    return user


def delete_account(page: Page):
    # Delete the temporary account created by this test.
    page.get_by_role("link", name=re.compile("Delete Account", re.I)).click()
    # Confirm that the account was deleted.
    expect(page.get_by_text("ACCOUNT DELETED!", exact=False)).to_be_visible()
    # Return to the home page.
    page.get_by_role("link", name="Continue").click()


def login_user(page: Page, user):
    # Open the login form.
    open_login(page)
    # Enter the account email.
    page.locator("[data-qa='login-email']").fill(user["email"])
    # Enter the account password.
    page.locator("[data-qa='login-password']").fill(user["password"])
    # Submit the login form.
    page.locator("[data-qa='login-button']").click()
    # Confirm that login succeeded.
    expect(page.get_by_text("Logged in as", exact=False)).to_be_visible()


def add_first_product(page: Page):
    # Open the products page.
    page.get_by_role("link", name=re.compile("Products", re.I)).click()
    # Find the first product card.
    first_product = page.locator(".product-image-wrapper").first
    # Open the product details page instead of hovering over the card.
    first_product.get_by_role("link", name=re.compile("View Product", re.I)).click()
    # Add the product from its details page; force bypasses ad overlays intercepting the click.
    page.get_by_role("button", name=re.compile("Add to cart", re.I)).click(force=True)
    # Open the cart from the confirmation dialog.
    page.get_by_role("link", name="View Cart").click()
    # Confirm that at least one product is in the cart.
    expect(page.locator("#cart_info_table tbody tr")).to_have_count(1)


def open_cart(page: Page):
    # Open the cart page directly; this works from any page and after login.
    page.goto(BASE_URL + "view_cart", wait_until="domcontentloaded")
    # Confirm that the cart page loaded.
    expect(page).to_have_url(re.compile("view_cart"))


def proceed_to_checkout(page: Page):
    # Open the cart page.
    open_cart(page)
    # Start checkout.
    page.get_by_text("Proceed To Checkout", exact=False).click()


def place_test_order(page: Page):
    # Confirm the checkout page is displayed.
    expect(page).to_have_url(re.compile("checkout"))
    # Check that delivery and order details are present.
    expect(page.get_by_text("Address Details", exact=False)).to_be_visible()
    expect(page.get_by_text("Review Your Order", exact=False)).to_be_visible()
    # Add a note to the order.
    page.locator("textarea[name='message']").fill("Please deliver my test order.")
    # Continue to payment.
    page.get_by_role("link", name=re.compile("Place Order", re.I)).click()
    # Close any Google ad that appears.
    close_ads(page)
    # Wait for the payment form to become visible.
    expect(page.locator("[data-qa='name-on-card']")).to_be_visible()
    # Enter the cardholder name.
    page.locator("[data-qa='name-on-card']").fill("QA Test User")
    # Enter a test card number accepted by this practice website.
    page.locator("[data-qa='card-number']").fill("4111111111111111")
    # Enter the card security code.
    page.locator("[data-qa='cvc']").fill("123")
    # Enter the card expiration month and year.
    page.locator("[data-qa='expiry-month']").fill("12")
    page.locator("[data-qa='expiry-year']").fill("2030")
    # Submit the payment.
    page.locator("[data-qa='pay-button']").click()
    # Confirm that the order was placed successfully.
    expect(page.get_by_text("Congratulations! Your order has been confirmed!")).to_be_visible()


def subscribe(page: Page):
    # Scroll the subscription section into view.
    page.locator("#susbscribe_email").scroll_into_view_if_needed()
    # Enter a unique email address.
    page.locator("#susbscribe_email").fill(unique_email())
    # Submit the subscription.
    page.locator("#subscribe").click()
    # Confirm the success message.
    expect(page.get_by_text("You have been successfully subscribed!", exact=False)).to_be_visible()

def close_ads(page: Page):
    # Get all iframes on the page.
    frames = page.frames
    # Check each iframe for a Google ad.
    for frame in frames:
        # Find the Close ad button.
        close_button = frame.get_by_role("button", name="Close ad")
        # Check whether the Close ad button exists.
        if close_button.count() > 0:
            # Check whether the Close ad button is visible.
            if close_button.first.is_visible():
                # Click the Close ad button.
                close_button.first.click(force=True, timeout=2000)
                # Stop checking after closing an ad.
                break
                
# TEST CASE 1: Register User
def test_case_01_register_user(page: Page):
    # Open the home page.
    open_home(page)
    # Register a new user.
    register_user(page)
    # Delete the account to leave the test clean.
    delete_account(page)


# TEST CASE 2: Login User with correct email and password
def test_case_02_login_correct_details(page: Page):
    # Open the home page.
    open_home(page)
    # Create a valid account as this test's precondition.
    user = register_user(page)
    # Log out so this test can perform a fresh login.
    page.get_by_role("link", name="Logout").click()
    # Log in with the valid credentials.
    login_user(page, user)
    # Delete the temporary account.
    delete_account(page)


# TEST CASE 3: Login User with incorrect email and password
def test_case_03_login_incorrect_details(page: Page):
    # Open the home page.
    open_home(page)
    # Open the login form.
    open_login(page)
    # Enter an email that is not registered.
    page.locator("[data-qa='login-email']").fill(unique_email())
    # Enter an incorrect password.
    page.locator("[data-qa='login-password']").fill("WrongPassword123")
    # Submit the login form.
    page.locator("[data-qa='login-button']").click()
    # Check the expected error.
    expect(page.get_by_text("Your email or password is incorrect!", exact=False)).to_be_visible()


# TEST CASE 4: Logout User
def test_case_04_logout_user(page: Page):
    # Open the home page.
    open_home(page)
    # Create an account for this test.
    user = register_user(page)
    # Log out.
    page.get_by_role("link", name="Logout").click()
    # Confirm the login page is displayed.
    expect(page.locator("[data-qa='login-button']")).to_be_visible()
    # Log back in to verify the logout did not delete the account.
    login_user(page, user)
    # Delete the temporary account.
    delete_account(page)


# TEST CASE 5: Register User with existing email
def test_case_05_register_existing_email(page: Page):
    # Open the home page.
    open_home(page)
    # Create an account so an existing email is available.
    user = register_user(page)
    # Log out of the account.
    page.get_by_role("link", name="Logout").click()
    # Open the signup form again.
    open_login(page)
    # Enter a different name and the already-registered email.
    page.locator("[data-qa='signup-name']").fill("Duplicate User")
    page.locator("[data-qa='signup-email']").fill(user["email"])
    # Submit the duplicate signup.
    page.locator("[data-qa='signup-button']").click()
    # Check the duplicate-email error.
    expect(page.get_by_text("Email Address already exist!", exact=False)).to_be_visible()
    # Log in with the original account.
    login_user(page, user)
    # Delete the original account.
    delete_account(page)


# TEST CASE 6: Contact Us Form
def test_case_06_contact_us_form(page: Page):
    # Create a small upload file for the contact form.
    UPLOAD_FILE.write_text("Playwright test upload", encoding="utf-8")
    # Open the home page.
    open_home(page)
    # Open Contact Us.
    page.get_by_role("link", name=re.compile("Contact us", re.I)).click()
    # Check the contact form heading.
    expect(page.get_by_text("GET IN TOUCH", exact=False)).to_be_visible()
    # Fill in the contact details.
    page.locator("[data-qa='name']").fill("QA Tester")
    page.locator("[data-qa='email']").fill(unique_email())
    page.locator("[data-qa='subject']").fill("Automation test")
    page.locator("[data-qa='message']").fill("This is a Playwright contact form test.")
    # Attach the test file.
    page.locator("input[type='file']").set_input_files(str(UPLOAD_FILE))
    # Accept the browser confirmation dialog when the form is submitted.
    page.once("dialog", lambda dialog: dialog.accept())
    # Submit the contact form.
    page.locator("[data-qa='submit-button']").click()
    # Check the success message.
    expect(page.locator("#contact-page").get_by_text(
        "Success! Your details have been submitted successfully.", exact=False
    )).to_be_visible()
    # Return to the home page.
    home_button = page.locator("a.btn-success[href='/']")
    # Click the Home button.
    home_button.click(force=True)
    # Close any Google ad that appears.
    close_ads(page)
    # Click Home again if still on the Contact Us page.
    if "contact_us" in page.url:
        home_button.click(force=True)
    # Confirm the home page is open.
    expect(page).to_have_url(re.compile(r"https://www\.automationexercise\.com/?$"))

# TEST CASE 7: Verify Test Cases Page
def test_case_07_test_cases_page(page: Page):
    # Open the home page.
    open_home(page)
    # Open the Test Cases page.
    page.get_by_role("link", name="Test Cases", exact=True).click()
    # Check the page URL.
    expect(page).to_have_url(re.compile("test_cases"))
    # Check the page heading.
    expect(page.get_by_role("heading", name="Test Cases", exact=True)).to_be_visible()


# TEST CASE 8: Verify All Products and product detail page
def test_case_08_products_and_product_details(page: Page):
    # Open the home page.
    open_home(page)
    # Open the products page.
    page.get_by_role("link", name=re.compile("Products", re.I)).click()
    # Confirm the products page.
    expect(page).to_have_url(re.compile("products"))
    expect(page.get_by_text("ALL PRODUCTS", exact=False)).to_be_visible()
    # Confirm product cards are displayed.
    expect(page.locator(".features_items .product-image-wrapper").first).to_be_visible()
    # Open the first product's details.
    page.locator(".product-image-wrapper").first.get_by_role("link", name=re.compile("View Product", re.I)).click()
    # Confirm the product details page.
    expect(page).to_have_url(re.compile("product_details"))
    # Check the product information labels.
    for label in ["Category", "Rs.", "Availability", "Condition", "Brand"]:
        # Confirm each product detail is displayed.
        expect(page.get_by_text(label, exact=False).first).to_be_visible()


# TEST CASE 9: Search Product
def test_case_09_search_product(page: Page):
    # Open the home page.
    open_home(page)
    # Open the products page.
    page.get_by_role("link", name=re.compile("Products", re.I)).click()
    # Search for a product.
    page.locator("#search_product").fill("Blue Top")
    # Submit the search.
    page.locator("#submit_search").click()
    # Confirm the searched-products heading.
    expect(page.get_by_text("SEARCHED PRODUCTS", exact=False)).to_be_visible()
    # Confirm at least one matching product appears.
    expect(page.locator(".features_items .product-image-wrapper").first).to_be_visible()


# TEST CASE 10: Verify Subscription in home page
def test_case_10_home_subscription(page: Page):
    # Open the home page.
    open_home(page)
    # Subscribe using a unique email address.
    subscribe(page)


# TEST CASE 11: Verify Subscription in Cart page
def test_case_11_cart_subscription(page: Page):
    # Open the home page.
    open_home(page)
    # Open the cart page directly.
    open_cart(page)
    # Subscribe from the cart page.
    subscribe(page)


# TEST CASE 12: Add Products in Cart
def test_case_12_add_products_to_cart(page: Page):
    # Open the home page.
    open_home(page)
    # Open the products page.
    page.get_by_role("link", name=re.compile("Products", re.I)).click()
    # Add the first product.
    first_product = page.locator(".product-image-wrapper").nth(0)
    first_product.hover()
    first_product.locator("a.add-to-cart").first.click()
    # Continue shopping from the confirmation dialog.
    page.get_by_role("button", name="Continue Shopping").click()
    # Add the second product.
    second_product = page.locator(".product-image-wrapper").nth(1)
    second_product.hover()
    second_product.locator("a.add-to-cart").first.click()
    # Open the cart.
    page.get_by_role("link", name="View Cart").click()
    # Confirm two products are present.
    expect(page.locator("#cart_info_table tbody tr")).to_have_count(2)
    # Confirm each product has a price and quantity.
    expect(page.locator("#cart_info_table .cart_price").nth(0)).to_be_visible()
    expect(page.locator("#cart_info_table .cart_quantity").nth(0)).to_be_visible()


# TEST CASE 13: Verify Product quantity in Cart
def test_case_13_product_quantity_in_cart(page: Page):
    # Open the home page.
    open_home(page)
    # Open the first product's details.
    page.locator(".product-image-wrapper").first.get_by_role("link", name=re.compile("View Product", re.I)).click()
    # Confirm the product details page.
    expect(page).to_have_url(re.compile("product_details"))
    # Change the quantity to four.
    page.locator("#quantity").fill("4")
    # Add the product to the cart.
    page.get_by_role("button", name=re.compile("Add to cart", re.I)).click()
    # Open the cart from the confirmation dialog.
    page.get_by_role("link", name="View Cart").click()
    # Confirm the quantity is four.
    expect(page.locator(".cart_quantity")).to_contain_text("4")


# TEST CASE 14: Place Order - Register while Checkout
def test_case_14_register_during_checkout(page: Page):
    # Open the home page.
    open_home(page)
    # Add a product to the cart.
    add_first_product(page)
    # Start checkout.
    proceed_to_checkout(page)
    # Choose Register / Login in the checkout prompt.
    page.get_by_role("link", name="Register / Login").click()
    # Register a new user.
    register_user(page)
    # Return to the cart directly.
    open_cart(page)
    # Start checkout again.
    proceed_to_checkout(page)
    # Complete the order.
    place_test_order(page)
    # Delete the temporary account.
    page.get_by_role("link", name="Delete Account").click()
    # Confirm account deletion.
    expect(page.get_by_text("ACCOUNT DELETED!", exact=False)).to_be_visible()


# TEST CASE 15: Place Order - Register before Checkout
def test_case_15_register_before_checkout(page: Page):
    # Open the home page.
    open_home(page)
    # Register a new user before adding products.
    register_user(page)
    # Add a product to the cart.
    add_first_product(page)
    # Start checkout.
    proceed_to_checkout(page)
    # Complete the order.
    place_test_order(page)
    # Delete the temporary account.
    page.get_by_role("link", name=re.compile("Delete Account", re.I)).click()
    # Confirm account deletion.
    expect(page.get_by_text("ACCOUNT DELETED!", exact=False)).to_be_visible()


# TEST CASE 16: Place Order - Login before Checkout
def test_case_16_login_before_checkout(page: Page):
    # Open the home page.
    open_home(page)
    # Create an account for this test.
    user = register_user(page)
    # Log out to make the test perform a real login.
    page.get_by_role("link", name="Logout").click()
    # Log in with the account created above.
    login_user(page, user)
    # Add a product to the cart.
    add_first_product(page)
    # Start checkout.
    proceed_to_checkout(page)
    # Complete the order.
    place_test_order(page)
    # Delete the temporary account.
    page.get_by_role("link", name=re.compile("Delete Account", re.I)).click()
    # Confirm account deletion.
    expect(page.get_by_text("ACCOUNT DELETED!", exact=False)).to_be_visible()


# TEST CASE 17: Remove Products From Cart
def test_case_17_remove_product_from_cart(page: Page):
    # Open the home page.
    open_home(page)
    # Add a product to the cart.
    add_first_product(page)
    # Remove the product from the cart.
    page.locator(".cart_quantity_delete").first.click()
    # Confirm the cart is empty.
    expect(page.get_by_text("Cart is empty", exact=False)).to_be_visible()


# TEST CASE 18: View Category Products
def test_case_18_view_category_products(page: Page):
    # Open the home page.
    open_home(page)
    # Confirm the category sidebar is visible.
    expect(page.locator("#accordian")).to_be_visible()
    # Expand Women categories.
    page.locator("#accordian").get_by_text("Women", exact=True).click()
    # Open the Tops subcategory.
    page.locator("#accordian").get_by_role("link", name="Tops").click()
    # Confirm the category page is displayed.
    expect(page).to_have_url(re.compile("category_products"))
    expect(page.get_by_text("WOMEN - TOPS PRODUCTS", exact=False)).to_be_visible()
    # Expand Men categories.
    page.locator("#accordian").get_by_text("Men", exact=True).click()
    # Open a Men subcategory.
    page.locator("#accordian").get_by_role("link", name="Tshirts", exact=False).click()
    # Confirm a category page is displayed.
    expect(page).to_have_url(re.compile("category_products"))


# TEST CASE 19: View & Cart Brand Products
def test_case_19_view_brand_products(page: Page):
    # Open the home page.
    open_home(page)
    # Open the products page.
    page.get_by_role("link", name="Products").click()
    # Confirm the brands sidebar is visible.
    expect(page.get_by_role("heading", name="Brands")).to_be_visible()
    # Open the Polo brand.
    page.get_by_role("link", name=re.compile(r"Polo")).click()
    # Confirm the Polo brand page.
    expect(page).to_have_url(re.compile("brand_products"))
    expect(page.get_by_text("BRAND - POLO PRODUCTS", exact=False)).to_be_visible()
    # Open another brand.
    page.get_by_role("link", name=re.compile(r"H&M")).click()
    # Confirm the second brand page.
    expect(page).to_have_url(re.compile("brand_products"))
    expect(page.locator(".features_items .product-image-wrapper").first).to_be_visible()


# TEST CASE 20: Search Products and Verify Cart After Login
def test_case_20_search_cart_after_login(page: Page):
    # Open the home page.
    open_home(page)
    # Create an account for the login part of this test.
    user = register_user(page)
    # Log out before searching for products.
    page.get_by_role("link", name="Logout").click()
    # Open the products page.
    page.get_by_role("link", name="Products").click()
    # Search for a product.
    page.locator("#search_product").fill("Blue Top")
    # Submit the search.
    page.locator("#submit_search").click()
    # Confirm search results are visible.
    expect(page.get_by_text("SEARCHED PRODUCTS", exact=False)).to_be_visible()
    # Open the first matching product's details.
    result = page.locator(".features_items .product-image-wrapper").first
    result.get_by_role("link", name=re.compile("View Product", re.I)).click()
    # Add the product without hovering over an ad-covered product card.
    page.get_by_role("button", name=re.compile("Add to cart", re.I)).click(force=True)
    # Open the cart.
    page.get_by_role("link", name="View Cart").click()
    # Confirm the product is in the cart before login.
    expect(page.locator("#cart_info_table tbody tr")).to_have_count(1)
    # Log in.
    login_user(page, user)
    # Reopen the cart after login.
    open_cart(page)
    # Confirm the product remains in the cart.
    expect(page.locator("#cart_info_table tbody tr")).to_have_count(1)
    # Delete the temporary account.
    delete_account(page)


# TEST CASE 21: Add review on product
def test_case_21_add_product_review(page: Page):
    # Open the home page.
    open_home(page)
    # Open the products page.
    page.get_by_role("link", name=re.compile("Products", re.I)).click()
    # Open the first product.
    page.locator(".product-image-wrapper").first.get_by_role("link", name=re.compile("View Product", re.I)).click()
    # Confirm the review form is visible.
    expect(page.get_by_text("WRITE YOUR REVIEW", exact=False)).to_be_visible()
    # Fill in the review details.
    page.locator("#name").fill("QA Tester")
    page.locator("#email").fill(unique_email())
    page.locator("#review").fill("This product review was submitted by an automated test.")
    # Submit the review.
    page.locator("#button-review").click()
    # Confirm the success message.
    expect(page.get_by_text("Thank you for your review.", exact=False)).to_be_visible()


# TEST CASE 22: Add to cart from Recommended items
def test_case_22_recommended_item_to_cart(page: Page):
    # Open the home page.
    open_home(page)
    # Scroll to the recommended items section.
    page.locator("#recommended-item-carousel").scroll_into_view_if_needed()
    # Confirm the section is visible.
    expect(page.get_by_text("RECOMMENDED ITEMS", exact=False)).to_be_visible()
    # Add the first recommended item to the cart.
    recommended = page.locator("#recommended-item-carousel")
    recommended.get_by_text("Add to cart", exact=True).first.click()
    # Open the cart.
    page.get_by_role("link", name="View Cart").click()
    # Confirm a product is in the cart.
    expect(page.locator("#cart_info_table tbody tr").first).to_be_visible()


# TEST CASE 23: Verify address details in checkout page
def test_case_23_checkout_address_details(page: Page):
    # Open the home page.
    open_home(page)
    # Register a user and keep the returned address details.
    user = register_user(page)
    # Add a product to the cart.
    add_first_product(page)
    # Start checkout.
    proceed_to_checkout(page)
    # Confirm the delivery address contains the registered user's details.
    delivery = page.locator("#address_delivery")
    expect(delivery).to_contain_text(user["first"])
    expect(delivery).to_contain_text(user["last"])
    expect(delivery).to_contain_text(user["address"])
    expect(delivery).to_contain_text(user["city"])
    expect(delivery).to_contain_text(user["zip"])
    # Confirm the billing address contains the registered user's details.
    billing = page.locator("#address_invoice")
    expect(billing).to_contain_text(user["first"])
    expect(billing).to_contain_text(user["last"])
    expect(billing).to_contain_text(user["address"])
    expect(billing).to_contain_text(user["city"])
    expect(billing).to_contain_text(user["zip"])
    # Delete the temporary account.
    page.get_by_role("link", name=re.compile("Delete Account", re.I)).click()
    # Confirm account deletion.
    expect(page.get_by_text("ACCOUNT DELETED!", exact=False)).to_be_visible()


# TEST CASE 24: Download Invoice after purchase order
def test_case_24_download_invoice(page: Page):
    # Open the home page.
    open_home(page)
    # Add a product to the cart.
    add_first_product(page)
    # Start checkout as a guest.
    proceed_to_checkout(page)
    # Choose Register / Login in the checkout prompt.
    page.get_by_role("link", name="Register / Login").click()
    # Create a temporary account.
    register_user(page)
    # Return to the cart directly.
    open_cart(page)
    # Start checkout again.
    proceed_to_checkout(page)
    # Check the checkout details.
    expect(page.get_by_text("Address Details", exact=False)).to_be_visible()
    expect(page.get_by_text("Review Your Order", exact=False)).to_be_visible()
    # Add an order comment.
    page.locator("textarea[name='message']").fill("Invoice download test.")
    # Complete the order using the reusable helper.
    place_test_order(page)
    # Start waiting for the invoice download before clicking the link.
    with page.expect_download() as download_info:
        # Click Download Invoice.
        page.get_by_role("link", name="Download Invoice").click()
    # Get the completed download.
    download = download_info.value
    # Confirm the downloaded file has a filename.
    assert download.suggested_filename
    # Continue from the order confirmation page.
    page.get_by_role("link", name="Continue").click()
    # Confirm that the home page is open.
    expect(page).to_have_url(re.compile(r"https://www\.automationexercise\.com/?$"))
    # Confirm that the account is still logged in.
    expect(page.get_by_text("Logged in as", exact=False)).to_be_visible()
    # Delete the temporary account.
    page.get_by_role("link", name="Delete Account").click()
    # Confirm that the account was deleted.
    expect(page.get_by_text("ACCOUNT DELETED!", exact=False)).to_be_visible()



# TEST CASE 25: Scroll Up using Arrow button and Scroll Down
def test_case_25_scroll_up_with_arrow(page: Page):
    # Open the home page.
    open_home(page)
    # Scroll to the bottom of the page.
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    # Confirm the subscription section is visible.
    expect(page.get_by_text("SUBSCRIPTION", exact=False)).to_be_visible()
    # Click the scroll-to-top arrow.
    page.locator("#scrollUp").click()
    # Confirm the main home-page heading is visible.
    expect(page.get_by_role("heading", name=re.compile("Full-Fledged practice website")).first).to_be_visible()


# TEST CASE 26: Scroll Up without Arrow button and Scroll Down
def test_case_26_scroll_up_without_arrow(page: Page):
    # Open the home page.
    open_home(page)
    # Scroll to the bottom of the page.
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    # Confirm the subscription section is visible.
    expect(page.get_by_text("SUBSCRIPTION", exact=False)).to_be_visible()
    # Scroll back to the top without clicking the arrow.
    page.evaluate("window.scrollTo(0, 0)")
    # Confirm the main home-page heading is visible.
    expect(page.get_by_role("heading", name=re.compile("Full-Fledged practice website")).first).to_be_visible()
