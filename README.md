# 🍌 Nano Banana Photocard Auto-Publisher

A full-stack, AI-powered content generation pipeline designed specifically to produce thematic photocards featuring **simple Bengali (Bangla) quotes** and automatically publish them seamlessly to a Facebook Page.

Currently built out for **The Bengali Stoic**, the bot utilizes Gemini's powerful API to formulate engaging quotes on topics such as Dark Psychology, Stoicism, and Life Hacks. It then pairs these exact concepts with beautiful, rustic-style background graphics rendered via Pollinations AI. Finally, using a headless Chrome engine, it perfectly watermarks and renders an aesthetic photocard and immediately uploads it natively to the Facebook Page's Feed.

## 🚀 Key Features
- **Auto-Pilot Publishing Mode:** Comes with a background auto-publisher (`auto_publisher.py`) that randomly selects engaging psychological/stoic topics and routinely pushes brand-new, unique content exactly every hour. 
- **AI Text Engine:** Uses `gemini-2.5-flash` to write simple, impactful conversational Bengali quotes effortlessly.
- **AI Graphic Engine:** Dynamically generates rustic, old paper style aesthetic images completely based on the topic.
- **Facebook Graph API Integration:** Directly publishes a clean media post perfectly formatted for the timeline, without standard heavy dependencies.
- **Streamlit Playground Sandbox:** Includes a standalone graphical dashboard (`app.py`) for you to manually test different themes or force-generate posts outside of the hourly bot sequence.

## 🛠️ Installation & Setup

### 1. Requirements
Ensure you have Python 3 installed. Navigate to your project directory and install the required dependencies:
```bash
pip install -r requirements.txt
```

### 2. Environment Variables (`.env`)
You must configure your `.env` file for the bot to communicate securely with Google and Facebook. Create a `.env` file in the root directory and add the following keys:
```env
GEMINI_API_KEY=your_gemini_api_key_here
FB_PAGE_ID=your_facebook_page_id_here
FB_ACCESS_TOKEN=your_permanent_facebook_page_access_token_here
```

### 3. Image Fallback Config (Optional)
If you wish, you can provide a direct image file named `tbs.jpg` in the root folder. If the background generator fails or times out, the script will safely default to this `tbs.jpg` file as the background image to ensure the system never crashes!

## ⚙️ How To Run the Bot

**1. Fully Automated Background Mode (Recommended)**
Double-click the **`run_auto_publisher.bat`** script on Windows. This will launch a low-resource background terminal that generates and predictably drops 1 fresh Facebook photocard per hour precisely around the clock.

**2. Manual Sandbox Mode**
If you want to view a visual layout of the photocard, force regenerate, or type in a unique custom topic manually via a slick UI:
```bash
streamlit run app.py
```

## 🏗️ Core Architecture
- `app.py`: Streamlit Sandbox Environment.
- `utils.py`: Contains the core API logic (Gemini calling, image rendering, HTML snapshot generation, native Facebook backend pushing).
- `auto_publisher.py`: The loop routine that leverages `utils.py` and a curated list of seed topics, putting the entire content machine on indefinite autopilot.

## 📜 License
*Designed exclusively for The Bengali Stoic.*
