import os
import time
import random
import base64
from datetime import datetime
from dotenv import load_dotenv

from utils import generate_quotes, generate_image, render_and_upload_to_facebook

# Load environment variables cleanly!
load_dotenv()

# The specific list of 30 compelling topics provided by the user
TOPICS = [
    "Winning Without Fighting: How to neutralize an argument before it even begins.",
    "The Power of Formlessness: Why being unpredictable makes you untouchable in business and life.",
    "Choose Your Terrain: How to physically and mentally set up your environment to guarantee daily productivity.",
    "The Art of Deception: Why you should never reveal your true goals to everyone.",
    "Knowing the Enemy (and Yourself): How radical self-awareness becomes your greatest weapon against failure.",
    "The Strategic Retreat: Why walking away from a toxic situation is a victory, not a surrender.",
    "Turning Strength into Weakness: How to use an opponent's arrogance or aggression against them.",
    "Mastering the Pause: The tactical advantage of taking three seconds before responding to an insult.",
    "Crossing the Rubicon: How to commit to a decision so fully that failure is no longer an option.",
    "Divide and Conquer: Breaking down massive, overwhelming life goals into effortless daily tasks.",
    "Spotting the Puppeteer: 3 subtle signs someone is trying to guilt-trip or manipulate you.",
    "The 'Gray Rock' Method: The ultimate psychological defense against narcissists and drama-seekers.",
    "The Psychology of Scarcity: Why making yourself less available instantly increases your perceived value.",
    "Weaponized Mirroring: How people use your own body language to build fake trust (and how to catch them).",
    "Love Bombing: Recognizing the dangerous, overwhelming first stage of a toxic relationship.",
    "The 'Door-in-the-Face' Technique: How manipulators get you to agree to big favors by asking for impossible ones first.",
    "Gaslighting 101: How to hold onto your reality when someone tries to distort it.",
    "Reading Micro-Expressions: What a fraction-of-a-second facial twitch tells you about someone's true intentions.",
    "The Power of the Awkward Silence: How to use silence in negotiations to make the other person reveal their hand.",
    "Anchoring Bias: Why you must always be the one to set the initial terms in any negotiation.",
    "The 80/20 Rule Applied to People: How to audit your social circle and cut out the 80% that drains your energy.",
    "Dopamine Fasting: A harsh but effective reset to make hard work feel rewarding again.",
    "The 2-Minute Rule: A psychological trick to instantly bypass procrastination and build momentum.",
    "Financial Camouflage: The strategic advantage of 'looking broke' to protect your peace and wealth.",
    "The Zeigarnik Effect: How to hack your brain's desire for completion to remember important information.",
    "Designing Your Morning Like a General: A ruthless morning routine to conquer the day before 8 AM.",
    "The Art of Saying 'No': How to decline requests firmly without apologizing, and earn more respect.",
    "Emotional Compartmentalization: How to leave your personal stress at home and your work stress at the office.",
    "Cold Exposure: The fast-track physical hack to building Stoic mental resilience.",
    "Strategic Rest: Why deliberate idleness is actually highly productive (and how it prevents burnout)."
]

def job():
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting background generation & auto-publish job...")
    
    topic = random.choice(TOPICS)
    print(f"Selected Topic: {topic}")
    
    # 1. Generate Quote
    try:
        print("Brainstorming quote directly using Gemini...")
        quotes = generate_quotes(topic)
        if not quotes:
            print("Failed to generate quote. Aborting this run.")
            return
        quote = quotes[0]
        print(f"Generated Quote: {quote}")
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return

    # 2. Generate Image Background
    try:
        print("Conceptualizing the underlying aesthetic background image...")
        img_prompt = f"A rustic, old paper style aesthetic background representing the concept of {topic}. Thematic concept: {quote}. Cinematic lighting, vintage texture, no text, no watermark, high quality."
        
        raw_img_bytes = generate_image(img_prompt)
        
        photocards = [{
            "id": 0,
            "quote": quote,
            "image_data": base64.b64encode(raw_img_bytes).decode()
        }]
    except Exception as e:
        print(f"Error generating image pipeline: {e}")
        return

    # 3. Publish Direct to Facebook
    fb_page_id = os.getenv("FB_PAGE_ID")
    fb_access_token = os.getenv("FB_ACCESS_TOKEN")
    
    if fb_page_id and fb_access_token:
        print("Uploading unified aesthetic photocard directly to Facebook...")
        try:
            post_link = render_and_upload_to_facebook(
                photocards,
                fb_page_id.strip(),
                fb_access_token.strip(),
                caption="" # Strictly zero caption, perfectly adhering to design!
            )
            print(f"🎉 Fully Automated Delivery! Successfully published to Facebook! Link: {post_link}")
        except Exception as e:
            print(f"Error uploading to Facebook: {e}")
    else:
        print("ERROR: Facebook credentials missing securely in `.env`. Cannot strictly publish.")


if __name__ == "__main__":
    print("===========================================")
    print("🍌 Nano Banana Background Auto-Publisher")
    print("===========================================")
    print(f"\nTopics loaded: {', '.join(TOPICS)}\n")
    
    # Define exact interval (1 Hour = 3600 seconds)
    RUN_INTERVAL_SECONDS = 3600
    
    # Trigger an immediate first run upon boot!
    job()
    
    # Infinite scheduler loop
    while True:
        next_run_time = datetime.fromtimestamp(time.time() + RUN_INTERVAL_SECONDS).strftime('%Y-%m-%d %H:%M:%S')
        print(f"\n[SLEEPING] Next scheduled automated post will be at: {next_run_time}")
        print("Keep this terminal window running gently in the background. Press CTRL+C at any time to stop.")
        
        time.sleep(RUN_INTERVAL_SECONDS)
        job()
