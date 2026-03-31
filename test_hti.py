from html2image import Html2Image
import os

try:
    print("Testing html2image Chrome/Edge executable search...")
    hti = Html2Image()
    print("Capturing Google.com...")
    hti.screenshot(url='https://www.google.com', save_as='test_google.png')
    if os.path.exists('test_google.png'):
        print("SCREENSHOT SUCCESS! html2image works perfectly.")
    else:
        print("FAILED: No file was created.")
except Exception as e:
    print(f"HTML2IMAGE CRASH: {e}")
