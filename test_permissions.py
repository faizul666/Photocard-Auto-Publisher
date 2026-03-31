import os, requests, json
from dotenv import load_dotenv

def main():
    load_dotenv(override=True)
    access_token = os.getenv('FB_ACCESS_TOKEN')
    page_id = os.getenv('FB_PAGE_ID')

    try:
        # Check if it's a page or user, and its published status
        res = requests.get(f'https://graph.facebook.com/v25.0/{page_id}?fields=name,is_published,link,category&access_token={access_token}', timeout=10)
        print('Entity Info:', json.dumps(res.json(), indent=2))
    except Exception as e:
        print('Error getting entity info:', e)

    try:
        # Check token scope and app info
        app_res = requests.get(f'https://graph.facebook.com/v25.0/debug_token?input_token={access_token}&access_token={access_token}', timeout=10)
        print('\nToken Info:', json.dumps(app_res.json(), indent=2))
    except Exception as e:
        print('Error getting token info:', e)

if __name__ == "__main__":
    main()
