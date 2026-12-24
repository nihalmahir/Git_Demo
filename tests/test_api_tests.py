#----------------------- IMPORTS ----------------------------#
import requests  # Send API requests.
import json  # Convert JSON responses into Python dictionaries.
import uuid  # Generate unique test data.


#=======================================================================
# PRE-TEST SETUP
#    Store reusable data in variables.
#=======================================================================

#----------------------- BASE URL ----------------------------#

BASE_URL = "https://automationexercise.com/api"


#----------------------- API ENDPOINTS -----------------------#

PRODUCTS_URL = f"{BASE_URL}/productsList"  # Products endpoint.
BRANDS_URL = f"{BASE_URL}/brandsList"  # Brands endpoint.
SEARCH_PRODUCT_URL = f"{BASE_URL}/searchProduct"  # Search endpoint.
VERIFY_LOGIN_URL = f"{BASE_URL}/verifyLogin"  # Login endpoint.
CREATE_ACCOUNT_URL = f"{BASE_URL}/createAccount"  # Create account endpoint.
DELETE_ACCOUNT_URL = f"{BASE_URL}/deleteAccount"  # Delete account endpoint.
UPDATE_ACCOUNT_URL = f"{BASE_URL}/updateAccount"  # Update account endpoint.
USER_DETAILS_URL = f"{BASE_URL}/getUserDetailByEmail"  # User details endpoint.
#----------------------- TEST DATA ---------------------------#

TEST_PASSWORD = "TestPassword123"  # Generic password for testing.


#----------------------- TEST USER DATA ---------------------------#

def create_test_user_data():
    # Generate a unique email for this test.
    test_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    # Store fake user information in a dictionary.
    user_data = {
        "name": "Test User",
        "email": test_email,
        "password": TEST_PASSWORD,
        "title": "Mr",
        "birth_date": "15",
        "birth_month": "5",
        "birth_year": "1997",
        "firstname": "Test",
        "lastname": "User",
        "company": "Test Company",
        "address1": "123 Test Street",
        "address2": "Apartment 1",
        "country": "United States",
        "zipcode": "10001",
        "state": "New York",
        "city": "New York",
        "mobile_number": "1234567890"
    }
    # Return the generated user data.
    return user_data
#==================================================================================
# 2: POST To All Products List
#    method : POST
#    assert : http response code 200 ; API response code 405 ; response message "This request method is not supported."
#===================================================================================
def test_post_to_all_products_list():
    #----------------------- SETUP ----------------------------#
    response = requests.post("https://automationexercise.com/api/productsList")                           #send request, store response
    response_data = json.loads(response.text) #store response in text file
    print(json.dumps(response_data, indent=4)) #display response as text
    
    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200           #HTTP status code
    assert response_data["responseCode"] == 405  #API response code 
    assert response_data["message"] == "This request method is not supported."                                   #response message
  

#=======================================================================    
# 3: GET All Brands List
#    method : GET
#    assert : response code 200 ; reponse message json all brands list
#=======================================================================
def test_get_all_brands_list():
    #----------------------- SETUP ----------------------------#
    response =requests.get("https://automationexercise.com/api/brandsList")
    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent =4))
    
    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200
    assert "brands" in response_data # response data contains "brands" key
    assert len(response_data["brands"]) > 0 #brands list not empty
    
       
#===========================================================================================    
# 4: PUT To All Brands List
#    Method: PUT
#    Assert : API response code 405 ; response message "this request method is not supported."
#===========================================================================================    
def test_put_to_all_brands_list():
    #Setup : 
    #   send request & store in response object ;
    #   extract the text content of the response message and store in response_data object
    #   print the response_data object
    response = requests.put("https://automationexercise.com/api/brandsList")
    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent=4))    
    
    #assertions
    assert response.status_code == 200
    assert response_data["responseCode"] == 405
    assert response_data["message"] == "This request method is not supported."
    

#======================================================================= 
# 5: POST To To Search Product
#    Method: POST
#    Assert: HTTP response code 200 ; API response code 200
#======================================================================= 
def test_post_to_search_product():
    #----------------------- SETUP ----------------------------#
    # Store the search parameter.
    # Send a POST request with the search parameter.
    # Convert response text into JSON.
    # Display the response data.
    
    search_data = { "search_product": "top"}
    response = requests.post(SEARCH_PRODUCT_URL,data=search_data) 
    response_data = json.loads(response.text)
    
    print(json.dumps(response_data, indent=4))

    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200  #Verify HTTP code.
    assert response_data["responseCode"] == 200  # Verify API response code.
    assert "products" in response_data # Verify products key exists.
    assert len(response_data["products"]) > 0 # Verify search results are not empty.


#=======================================================================
# 6: POST To Search Product Without search_product Parameter
#    Method: POST
#    Assert: HTTP response code 200 ; API response code 400
#=======================================================================

def test_post_to_search_product_without_parameter():
    #----------------------- SETUP ----------------------------#
    # Send a POST request without search parameters.
    response = requests.post(SEARCH_PRODUCT_URL)
    
    # Convert response text into JSON ; then display it
    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent=4))

    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200
    assert response_data["responseCode"] == 400
    assert response_data["message"] == "Bad request, search_product parameter is missing in POST request."


#=======================================================================
# 7: POST To Verify Login With Valid Details
#    Method: POST
#    Assert: HTTP response code 200 ; API response code 200
#=======================================================================

def test_post_to_verify_login_valid_details():
    #----------------------- SETUP ----------------------------#
    # Step 1: Generate unique test user data.
    user_data = create_test_user_data()

    # Step 1: Create a temporary account.
    create_response = requests.post(CREATE_ACCOUNT_URL, data=user_data)
    create_data = json.loads(create_response.text)
    print(json.dumps(create_data, indent=4))
    assert create_data["responseCode"] == 201

    # Step 2: Prepare login information; send request with login details
    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }
    response = requests.post(
        VERIFY_LOGIN_URL,
        data=login_data
    )

    #convert and display response data
    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent=4))

    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200
    assert response_data["responseCode"] == 200
    assert response_data["message"] == "User exists!"
    
    #---------------------- CLEANUP ------------------------#
    # Delete the temporary account.
    delete_response = requests.delete(
        DELETE_ACCOUNT_URL,
        data=login_data
    )
    delete_data = json.loads(delete_response.text)
    assert delete_data["responseCode"] == 200

#======================================================================
# 8: POST To Verify Login Without Email Parameter
#    Method: POST
#    Assert: HTTP response code 200 ; API response code 400
#======================================================================

def test_post_to_verify_login_without_email():
    #----------------------- SETUP ----------------------------#
    # Store login details without an email.
    login_data = {
        "password": TEST_PASSWORD
    }
    # Send a POST request with missing email.
    response = requests.post(
        VERIFY_LOGIN_URL,
        data=login_data
    )
    
    # Convert response text into JSON ; Display the response data.
    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent=4))

    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200
    assert response_data["responseCode"] == 400
    assert response_data["message"] == "Bad request, email or password parameter is missing in POST request."
    
#======================================================================
# 8: POST To Verify Login Without Email Parameter
#    Method: POST
#    Assert: HTTP response code 200 ; API response code 400
#======================================================================

def test_post_to_verify_login_without_email():
    #----------------------- SETUP ----------------------------#
    # Store login details without an email.
    login_data = {
        "password": TEST_PASSWORD
    }
    # Send a POST request with the missing email parameter.
    response = requests.post(
        VERIFY_LOGIN_URL,
        data=login_data
    )

    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent=4))

    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200
    assert response_data["responseCode"] == 400
    assert response_data["message"] == "Bad request, email or password parameter is missing in POST request."
 
#=======================================================================
# 14: GET User Account Detail By Email
#     Method: GET
#     Assert: HTTP response code 200 ; API response code 200
#=======================================================================
def test_get_user_account_detail_by_email():
    #----------------------- SETUP ----------------------------#
    # Generate a unique email address.
    email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    # Store user registration details.
    user_data = {
        "name": "Test User",
        "email": email,
        "password": TEST_PASSWORD,
        "title": "Mr",
        "birth_date": "15",
        "birth_month": "5",
        "birth_year": "1997",
        "firstname": "Test",
        "lastname": "User",
        "company": "Test Company",
        "address1": "123 Test Street",
        "address2": "Apartment 1",
        "country": "United States",
        "zipcode": "10001",
        "state": "New York",
        "city": "New York",
        "mobile_number": "1234567890"
    }
    # Create the account first.
    create_response = requests.post(
        CREATE_ACCOUNT_URL,
        data=user_data
    )
    assert create_response.status_code == 200
    create_data = json.loads(create_response.text)
    assert create_data["responseCode"] == 201

    # Store email parameter for the GET request.
    user_email = {
        "email": email
    }

    # Send a GET request to retrieve user details.
    response = requests.get(
        USER_DETAILS_URL,
        params=user_email
    )
    
    response_data = json.loads(response.text)
    print(json.dumps(response_data, indent=4))

    #---------------------- ASSERTIONS ------------------------#
    assert response.status_code == 200
    assert response_data["responseCode"] == 200
    assert "user" in response_data
    # Verify returned email matches the registered email.
    assert response_data["user"]["email"] == email