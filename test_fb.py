import os
from dotenv import load_dotenv

# Force environment overrides to guarantee newly pasted keys are seen
load_dotenv(override=True)

fb_page_id = os.getenv("FB_PAGE_ID")
fb_access_token = os.getenv("FB_ACCESS_TOKEN")

print(f"PAGE ID FOUND: {bool(fb_page_id and len(fb_page_id) > 5)}")
print(f"ACCESS TOKEN FOUND: {bool(fb_access_token and len(fb_access_token) > 20)}")

if fb_page_id and fb_access_token:
    try:
        import requests
        print(f"Pinging Facebook Graph API v25.0 for Page ID: {fb_page_id}...")
        res = requests.get(f"https://graph.facebook.com/v25.0/{fb_page_id}?access_token={fb_access_token}")
        print(f"RESPONSE CODE: {res.status_code}")
        print(f"RESPONSE BODY: {res.text}")
    except Exception as e:
        print(f"NETWORK ERROR: {e}")
else:
    print("ERROR: Tokens are missing or invalid in .env file.")
