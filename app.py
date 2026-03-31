import streamlit as st
import os
import time
import base64
import streamlit.components.v1 as components
from dotenv import load_dotenv
from utils import generate_quotes, generate_image

# Load environment variables
load_dotenv()

st.set_page_config(page_title="Photocard Generator", page_icon="🍌", layout="wide")

st.title("🍌 Nano Banana Photocard Generator")
st.markdown("Enter a topic (e.g., *Philosophy, Dark Psychology, Art of War*) and we'll generate 1 unique AI-driven quote and a beautiful image, perfectly crafted as an aesthetic photocard for you to download.")

# Side bar for optional API Key input if not in .env
with st.sidebar:
    st.header("⚙️ Configuration")
    user_api_key = st.text_input("Gemini API Key (optional if in .env)", type="password")
    if user_api_key:
        os.environ["GEMINI_API_KEY"] = user_api_key
        
    st.markdown("---")
    st.markdown("*Uses Gemini 2.5 for text & Nano Banana image generation pipeline.*")
    
    st.markdown("---")
    st.header("📲 Facebook Auto-Share")
    fb_caption = ""

topic = st.text_input("Enter your topic:", placeholder="e.g. Eastern Wisdom")

if st.button("Generate Photocards"):
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            st.error("⚠️ Please provide a Gemini API Key in the sidebar or via the `.env` file to generate text.")
            st.stop()
            
        with st.spinner(f"Brainstorming quotes about `{topic}`..."):
            try:
                quotes = generate_quotes(topic)
                if not quotes:
                    st.error("Failed to generate quotes. Please try another topic.")
                    st.stop()
            except Exception as e:
                st.error(f"Error calling Gemini API: {e}")
                st.stop()
                
        st.success("Quotes generated! Now conceptualizing the images...")
        
        # Displaying them in a grid
        columns = st.columns(5)
        
        # Store photocards in session state so they persist across interactions
        if "photocards" not in st.session_state:
            st.session_state.photocards = []
            
        st.session_state.photocards.clear()
        
        progress_bar = st.progress(0)
        
        for i, quote in enumerate(quotes):
            # Form image generation prompt (now unique per-quote to ensure varied backgrounds!)
            img_prompt = f"A rustic, old paper style aesthetic background representing the concept of {topic}. Thematic concept: {quote}. Cinematic lighting, vintage texture, no text, no watermark, high quality."
            
            with st.spinner("Generating image..."):
                try:
                    # Generate the raw background image
                    raw_img_bytes = generate_image(img_prompt)
                    
                    st.session_state.photocards.append({
                        "id": i,
                        "quote": quote,
                        "image_data": base64.b64encode(raw_img_bytes).decode()
                    })
                except Exception as e:
                    st.error(f"Error generating image: {e}")
                    
            progress_bar.progress(1.0)
            
        # (End of Generation block)
        st.success("Successfully cached local resources! Auto-sharing to Facebook...")

        # Initiate immediate Facebook API Upload sequence
        fb_page_id = os.getenv("FB_PAGE_ID")
        fb_access_token = os.getenv("FB_ACCESS_TOKEN")
        
        if fb_page_id and fb_access_token:
            with st.spinner("Spinning up backend rendering engine to safely compile & publish this batch to Facebook. This might take roughly ~15 seconds..."):
                from utils import render_and_upload_to_facebook
                try:
                    post_id = render_and_upload_to_facebook(
                        st.session_state.photocards,
                        fb_page_id.strip(),
                        fb_access_token.strip(),
                        fb_caption
                    )
                    st.success(f"🎉 Fully Automated Delivery! Successfully published Carousel to Facebook! Post ID: {post_id}")
                    st.balloons()
                except Exception as e:
                    st.error(str(e))
        else:
            st.warning("⚠️ Facebook credentials missing in `.env`. Skipped auto-publishing to Facebook.")

# Only show the Display & Share tools if photocards actually exist in the background state
if "photocards" in st.session_state and len(st.session_state.photocards) > 0:
    st.subheader("Your Generated Photocards ✨")
    
    # Display 3 per row using columns
    cols = st.columns(3)
    
    for idx, card in enumerate(st.session_state.photocards):
        b64_img = card["image_data"]
        quote_text = card["quote"]
        
        # The HTML/JS Component directly utilizes Google's Noto Sans Bengali Webfont
        # and HTML2Canvas to seamlessly render & snapshot complex grammatical vectors directly from the browser!
        component_html = f"""
        <html>
        <head>
            <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
            <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@500;700&display=swap" rel="stylesheet">
            <style>
                body {{ margin: 0; padding: 10px; font-family: sans-serif; display: flex; flex-direction: column; align-items: center; background: transparent; }}
                #card-container {{
                    position: relative;
                    width: 100%;
                    max-width: 400px;
                    aspect-ratio: 1 / 1;
                    background-image: url('data:image/png;base64,{b64_img}');
                    background-size: cover;
                    background-position: center;
                    border-radius: 12px;
                    overflow: hidden;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    text-align: center;
                    box-shadow: 0 8px 16px rgba(0,0,0,0.3);
                }}
                .overlay {{
                    position: absolute;
                    top: 0; left: 0; right: 0; bottom: 0;
                    background: rgba(0, 0, 0, 0.45);
                }}
                .quote-text {{
                    position: relative;
                    z-index: 10;
                    font-family: 'Noto Sans Bengali', sans-serif;
                    color: white;
                    font-size: 22px;
                    line-height: 1.5;
                    padding: 24px;
                    padding-bottom: 40px;
                    text-shadow: 2px 2px 8px rgba(0,0,0,0.8);
                    font-weight: 700;
                }}
                .watermark {{
                    position: absolute;
                    bottom: 12px;
                    left: 0;
                    right: 0;
                    z-index: 10;
                    font-family: sans-serif;
                    color: rgba(255,255,255,0.8);
                    font-size: 11px;
                    letter-spacing: 1px;
                    text-shadow: 1px 1px 3px rgba(0,0,0,0.9);
                }}
                button {{
                    margin-top: 15px;
                    padding: 10px 20px;
                    font-size: 16px;
                    font-weight: bold;
                    color: white;
                    background-color: #FF4B4B;
                    border: none;
                    border-radius: 6px;
                    cursor: pointer;
                    transition: 0.3s;
                }}
                button:hover {{ background-color: #FF2B2B; box-shadow: 0 4px 8px rgba(255,75,75,0.4); }}
            </style>
        </head>
        <body>
            <div id="card-container">
                <div class="overlay"></div>
                <div class="quote-text">{quote_text}</div>
                <div class="watermark">© The Bengali Stoic</div>
            </div>
            <button onclick="downloadCard()">⬇️ Download Photocard {idx+1}</button>
            
            <script>
            function downloadCard() {{
                const card = document.getElementById("card-container");
                html2canvas(card, {{ scale: 2, useCORS: true }}).then(canvas => {{
                    let link = document.createElement('a');
                    link.download = 'photocard_{idx+1}.png';
                    link.href = canvas.toDataURL("image/png");
                    link.click();
                }});
            }}
            </script>
        </body>
        </html>
        """
        
        with cols[idx % 3]:
            components.html(component_html, height=480)
            
    # --- NEW FACEBOOK INTEGRATION UI ---
    st.markdown("---")
    st.subheader("🌐 Share to the World")
    st.markdown("*Your photo is now automatically published to your Facebook page immediately after it is generated! Click below if you need to manually republish it for any reason.*")
    if st.button("🚀 Manually Re-Publish to Facebook"):
        fb_page_id = os.getenv("FB_PAGE_ID")
        fb_access_token = os.getenv("FB_ACCESS_TOKEN")
        
        if not fb_page_id or not fb_access_token:
            st.error("Missing config! Please add your `FB_PAGE_ID` and `FB_ACCESS_TOKEN` directly into your `.env` file first!")
        else:
            with st.spinner("Spinning up backend rendering engine to compile & publish to Facebook. This might take roughly ~15 seconds..."):
                from utils import render_and_upload_to_facebook
                try:
                    post_id = render_and_upload_to_facebook(
                        st.session_state.photocards,
                        fb_page_id.strip(),
                        fb_access_token.strip(),
                        fb_caption
                    )
                    st.success(f"Successfully published Carousel! Post ID: {post_id}")
                    st.balloons()
                except Exception as e:
                    st.error(str(e))
