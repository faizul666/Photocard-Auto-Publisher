import os
import base64
from dotenv import load_dotenv
from utils import render_and_upload_to_facebook
from PIL import Image
from io import BytesIO

load_dotenv(override=True)
page_id = os.getenv("FB_PAGE_ID")
access_token = os.getenv("FB_ACCESS_TOKEN")

print("Generating dummy image...")
img = Image.new('RGB', (100, 100), color = 'blue')
output = BytesIO()
img.save(output, format="PNG")
b64_img = base64.b64encode(output.getvalue()).decode()

photocards = [
    {
        "quote": "TESTING NEW UTILS",
        "image_data": b64_img
    }
]

print("Calling render_and_upload_to_facebook...")
try:
    url = render_and_upload_to_facebook(photocards, page_id, access_token, "Testing utils.py fix")
    print("SUCCESS URL:", url)
except Exception as e:
    print("FAILED:", e)
