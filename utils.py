import os
import json
import textwrap
from io import BytesIO
from google import genai
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import urllib.request

def get_bengali_font():
    font_path = "kalpurush.ttf"
    
    # If a broken/incomplete font file exists, delete it over 50kb check
    if os.path.exists(font_path) and os.path.getsize(font_path) < 50000:
        os.remove(font_path)
        
    if not os.path.exists(font_path):
        print("Downloading Kalpurush Bengali font...")
        font_url = "https://raw.githubusercontent.com/hmoazzem/bangla-fonts/master/kalpurush.ttf"
        try:
            req = urllib.request.Request(font_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(font_path, 'wb') as out_file:
                out_file.write(response.read())
        except Exception as e:
            print(f"Failed to download Kalpurush font: {e}")
    return font_path

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment.")
    return genai.Client(api_key=api_key)

def generate_quotes(topic: str) -> list:
    """Uses Gemini LLM to generate 1 quote for a topic."""
    client = get_client()
    
    prompt = f"""Generate exactly 1 short, impactful quote. 
    The core inspiration is: '{topic}'. However, you do NOT have to stick strictly to this exact topic! Feel free to invent or explore similar, fresh topics related to practical life hacks, mental well-being, stoicism, dark psychology, or personal growth.
    The quote should be 2-3 lines long.
    IMPORTANT: The quote MUST be written in SIMPLE conversational Bengali (Bangla) language that is very easy for everyone to understand. Do not use overly formal or complex words.
    Return the result strictly as a JSON array containing a single string, without any markdown formatting or extra text.
    Example: ["প্রথম লাইন\\nদ্বিতীয় লাইন\\nতৃতীয় লাইন"]
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    
    text = response.text.replace("```json", "").replace("```", "").strip()
    try:
        quotes = json.loads(text)
        if len(quotes) != 1:
            quotes = (quotes + ["Bonus quote about " + topic])[:1]
        return quotes
    except json.JSONDecodeError:
        lines = [line.strip("- ") for line in text.split("\n") if len(line) > 5]
        return (lines + [f"Discover more about {topic}"])[:1]

def generate_image(prompt: str) -> bytes:
    """
    Attempts to generate an image via Pollinations API.
    If the external network blocks the python request (401/404),
    it seamlessly falls back to a beautiful mathematically generated 
    dark gradient background so your photocards never fail.
    """
    import requests
    import urllib.parse
    
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024"
    
    try:
        # Give the free API up to 30 seconds (image generation can take time)
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=40)
        response.raise_for_status()
        return response.content
    except Exception as network_error:
        print(f"Network API failed: {network_error}.")
        import os
        if os.path.exists("tbs.jpg"):
            print("Using tbs.jpg as fallback background.")
            with open("tbs.jpg", "rb") as f:
                return f.read()
                
        print("tbs.jpg not found. Using beautiful synthetic gradient fallback.")
        # FALLBACK: Generate a beautiful, unique dark gradient background
        # using Python's PIL library based on the prompt's hash
        import hashlib
        from PIL import Image, ImageDraw
        from io import BytesIO
        
        # Create a unique color based on the prompt
        hash_val = int(hashlib.md5(prompt.encode()).hexdigest(), 16)
        r = (hash_val & 0xFF0000) >> 16
        g = (hash_val & 0x00FF00) >> 8
        b = (hash_val & 0x0000FF)
        
        # Darken the colors a bit for aesthetics
        r, g, b = int(r * 0.4), int(g * 0.4), int(b * 0.4)
        
        # Create a 1024x1024 image
        img = Image.new('RGB', (1024, 1024), color=(20, 20, 25))
        draw = ImageDraw.Draw(img)
        
        # Draw a beautiful radial-like gradient overlay
        for i in range(500):
            alpha = int(255 * (1 - i/500))
            color = (r + int(i*0.1), g + int(i*0.2), b + int(i*0.3))
            # clamp
            color = tuple(min(255, max(0, c)) for c in color)
            # Draw circles from center
            radius = 1024 - (i * 2)
            if radius > 0:
                draw.ellipse([512-radius, 512-radius, 512+radius, 512+radius], outline=color, width=2)
                
        output = BytesIO()
        img.save(output, format="PNG")
        output.seek(0)
        return output.read()

def create_photocard(image_bytes: bytes, quote: str) -> BytesIO:
    """Takes an image and a quote and permanently overlays the quote."""
    img = Image.open(BytesIO(image_bytes)).convert("RGB")
    
    # Darken the image slightly so text is readable
    enhancer = ImageEnhance.Brightness(img)
    img = enhancer.enhance(0.6)
    
    draw = ImageDraw.Draw(img)
    width, height = img.size
    
    try:
        font_size = int(height * 0.05)
        font_path = get_bengali_font()
        # Enable the RAQM layout engine required for rendering complex Indic/Bengali scripts!
        try:
            font = ImageFont.truetype(font_path, font_size, layout_engine=ImageFont.Layout.RAQM)
        except (AttributeError, ValueError, NotImplementedError):
            # Fallback for systems that don't have RAQM compiled natively
            font = ImageFont.truetype(font_path, font_size)
    except OSError:
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()
        
    max_chars_per_line = 35 
    wrapped_quote = textwrap.fill(quote, width=max_chars_per_line)
    
    bbox = draw.multiline_textbbox((0, 0), wrapped_quote, font=font)
    text_width, text_height = bbox[2] - bbox[0], bbox[3] - bbox[1]
    
    x = (width - text_width) / 2
    y = (height - text_height) / 2
    
    shadow_offset = 3
    draw.multiline_text((x + shadow_offset, y + shadow_offset), wrapped_quote, font=font, fill=(0, 0, 0), align="center")
    draw.multiline_text((x, y), wrapped_quote, font=font, fill=(255, 255, 255), align="center")
    
    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)
    return output

def render_and_upload_to_facebook(photocards: list, page_id: str, access_token: str, caption: str) -> str:
    from html2image import Html2Image
    import requests
    import os
    import json
    import time
    
    # Fire up Edge/Chrome invisibly to recreate our exact Streamlit web views as files!
    hti = Html2Image(size=(1024, 1024))
    photo_ids = []
    
    try:
        for i, card in enumerate(photocards):
            b64_img = card["image_data"]
            quote_text = card["quote"]
            
            html_content = f"""
            <html>
            <head>
                <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@700&display=swap" rel="stylesheet">
                <style>
                    body {{ margin: 0; padding: 0; width: 1024px; height: 1024px; display: flex; align-items: center; justify-content: center; }}
                    #bg {{ width: 1024px; height: 1024px; background-image: url('data:image/png;base64,{b64_img}'); background-size: cover; background-position: center; display: flex; align-items: center; justify-content: center; text-align: center; position: relative; }}
                    #overlay {{ position: absolute; top:0; left:0; right:0; bottom:0; background: rgba(0,0,0,0.45); z-index: 1; }}
                    #quote {{ position: relative; z-index: 10; font-family: 'Noto Sans Bengali', sans-serif; color: white; font-size: 56px; line-height: 1.5; padding: 60px; text-shadow: 4px 4px 16px rgba(0,0,0,0.8); font-weight: 700; width: 90%; margin: 0 auto; }}
                    #watermark {{ position: absolute; bottom: 35px; left: 0; right: 0; z-index: 10; font-family: sans-serif; color: rgba(255,255,255,0.8); font-size: 24px; font-weight: 600; letter-spacing: 2px; text-shadow: 2px 2px 4px rgba(0,0,0,0.9); }}
                </style>
            </head>
            <body>
                <div id="bg">
                    <div id="overlay"></div>
                    <div id="quote">{quote_text}</div>
                    <div id="watermark">© The Bengali Stoic</div>
                </div>
            </body>
            </html>
            """
            
            file_name = f'temp_fb_post_{i}.png'
            hti.screenshot(html_str=html_content, save_as=file_name)
            
            # Step 1: Upload sequentially as Unpublished Page Photos attached to our token
            url = f"https://graph.facebook.com/v25.0/{page_id}/photos"
            with open(file_name, 'rb') as f:
                res = requests.post(url, data={
                    "published": 0,
                    "access_token": access_token
                }, files={"source": f})
                
            res_json = res.json()
            if "error" in res_json:
                raise Exception(f"Graph API Upload Error on Photo {i+1}: {res_json['error'].get('message', 'Unknown API Error')}")
                
            photo_ids.append(res_json["id"])
            
            if os.path.exists(file_name):
                os.remove(file_name)
                
        # Step 2: Bundle Media IDs into a single Carousel feed post
        feed_url = f"https://graph.facebook.com/v25.0/{page_id}/feed"
        
        # Facebook's AI Spam filter aggressively shadow-bans identical posts pushed repeatedly. 
        # But since user requested no caption, we send it without message.
        payload = {
            "access_token": access_token
        }
        if caption:
            payload["message"] = f"{caption} \n\n[Batch ID: {int(time.time())}]"
            
        # Explicitly map the array iteratively via explicit keys to bypass Facebook PHP JSON limitations!
        for index, pid in enumerate(photo_ids):
            payload[f"attached_media[{index}]"] = json.dumps({"media_fbid": pid})
            
        feed_res = requests.post(feed_url, data=payload)
        
        feed_json = feed_res.json()
        if "error" in feed_json:
            raise Exception(f"Facebook Feed Post Error: {feed_json['error'].get('message', 'Unknown API Error')}")
            
        # Parse the Post ID to generate a clickable link accurately!
        post_id = feed_json.get("id")
        try:
            # Query the Graph API for the true permalink
            verify_url = f"https://graph.facebook.com/v25.0/{post_id}?fields=permalink_url&access_token={access_token}"
            verify_res = requests.get(verify_url).json()
            if "permalink_url" in verify_res:
                return verify_res["permalink_url"]
        except Exception as e:
            print("Failed to fetch permalink:", e)
            
        # Fallback 
        if "_" in post_id:
            split_id = post_id.split('_')
            return f"https://www.facebook.com/{split_id[0]}/posts/{split_id[1]}"
        else:
            return f"https://www.facebook.com/{page_id}/posts/{post_id}"
        
    except Exception as e:
        raise Exception(f"Facebook Publishing Failed: {str(e)}")
