import os, json, requests, time
from dotenv import load_dotenv

load_dotenv(override=True)
page_id = os.getenv("FB_PAGE_ID")
access_token = os.getenv("FB_ACCESS_TOKEN")

print("Generating dummy image...")
from PIL import Image
img = Image.new('RGB', (100, 100), color = 'red')
img.save('dummy.png')

print("Uploading dummy image...")
url = f"https://graph.facebook.com/v25.0/{page_id}/photos"
with open('dummy.png', 'rb') as f:
    res = requests.post(url, data={"published": 0, "access_token": access_token}, files={"source": f})
res_json = res.json()
print("Upload response:", res_json)
photo_id = res_json.get("id")

print(f"\nAttempting to post to Feed using attached_media: {photo_id}...")
feed_url = f"https://graph.facebook.com/v25.0/{page_id}/feed"
data_payload = {
    "message": f"Diagnostic Test {time.time()}",
    "attached_media[0]": json.dumps({"media_fbid": photo_id}),
    "access_token": access_token
}

# Sending using dictionary expansion (the old reliable FB way)
feed_res = requests.post(feed_url, data=data_payload)
feed_json = feed_res.json()
print("Feed post response:", feed_json)

if "id" in feed_json:
    post_id = feed_json["id"]
    print(f"\nFetching post data to verify it actually attached the media! Post ID: {post_id}")
    verify_res = requests.get(f"https://graph.facebook.com/v25.0/{post_id}?fields=attachments,message,is_published,permalink_url&access_token={access_token}")
    print("Verification data:", json.dumps(verify_res.json(), indent=2))
