import re
import time
import requests
from playwright.sync_api import sync_playwright

API_URL = "https://dubai.dubizzle.tech/test_api/listings/create-bulk-listings/"

HEADERS = {
    "Content-Type": "application/json",
    "Cookie": "_gaexp=GAX1.2.kLnXp7g3JV9w5rZbQYZfgv.20333.1; default_site=2; ias=0; skybar_preference_False=hide; skybar_sess_False=4"
}

# 👉 categories list (you can extend)
CATEGORIES = [
    "electronics/televisions/lcd", 
    "electronics/televisions/led-lcd", 
    "electronics/televisions/oled-tvs", 
    "electronics/televisions/other", 
    "electronics/televisions/plasma", 
    "electronics/televisions/standard-crt",
    "electronics/wearable-technology/fitness-trackers",
    "electronics/wearable-technology/smart-watches", 
    "electronics/wearable-technology/vr-headsets"
]
# 👉 base URL pattern (listing page opens after API success)
BASE_URL = "https://dubai.dubizzle.tech/products/select/"


def extract_listing_id(url):
    uuids = re.findall(r'[0-9a-fA-F-]{36}', url)
    if len(uuids) < 2:
        raise Exception("Listing ID not found")
    return uuids[1]


def run_api(category):
    payload = {
        "listing_count": 1,
        "user_name": "techuser38@gmail.com",
        "category_name": category,
        "section_name": "classified",
        "set_expiry": True,
        "days_to_expire": 10
    }

    print("\nAPI CALL ->", category)

    try:
        response = requests.post(
            API_URL,
            json=payload,
            headers=HEADERS,
            timeout=30
        )

        print("Status:", response.status_code)

        # ✅ Only check status code
        if response.status_code in [200, 201]:
            print("API Success")
            return True

        print("API Failed")
        return False

    except Exception as e:
        print("API Exception:", str(e))
        return False


def run_playwright_extract(category):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        context = browser.new_context()

        # Cookie injection
        context.add_cookies([
            {
                "name": "mylisting_ab_test",
                "value": "variant",
                "domain": "dubai.dubizzle.tech",
                "path": "/"
            }
        ])

        page = context.new_page()

        # 1. Open site
        page.goto("https://dubai.dubizzle.tech/")
        page.wait_for_timeout(2000)

        # 2. Login
        page.click("//span[normalize-space()='Log in or sign up']")
        page.click("//button[@id='popup_login_link']")

        page.fill("//input[@id='popup_email']", "techuser38@gmail.com")
        page.fill("//input[@id='popup_password']", "Test@123")
        page.click("//button[@id='popup_login_btn']")

        page.wait_for_timeout(4000)

        # 3. Click popup button (your requirement)
        page.click('xpath=//*[@id="modal-body"]/div/div[2]/div/button[1]')
        page.wait_for_timeout(2000)

        # 4. Go to My Ads
        page.click("//button[@data-testid='header-ads-icon']")
        page.wait_for_timeout(3000)

        # 5. Open first listing
        page.locator("//tbody/tr[1]/td[2]//a").first.click()
        page.wait_for_timeout(3000)

        # 6. Click Extend
        page.locator("//tbody/tr[1]/td[6]//a[1]").click()
        page.wait_for_timeout(3000)

        # 7. Capture URL
        url = page.url

        browser.close()

        return url
# Initialize results list
RESULTS = []

# ---------------- MAIN FLOW ----------------
def run_flow():
    for category in CATEGORIES:

        print("\nRunning category:", category)

        # 1. API CALL
        if not run_api(category):
            print("API failed")
            continue

        # 2. UI FLOW
        url = run_playwright_extract(category)

        # 3. FIXED EXTRACTION
        listing_id = extract_listing_id(url)

        # 4. STORE CLEAN RESULT
        RESULTS.append({
            "category": category,
            "url": url,
            "listing_id": listing_id
        })

        time.sleep(2)

    # FINAL OUTPUT ONLY
    print("\nFINAL RESULTS:")
    print(RESULTS)


if __name__ == "__main__":
    run_flow()