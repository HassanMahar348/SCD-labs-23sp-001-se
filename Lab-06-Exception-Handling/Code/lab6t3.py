import time
import requests
from requests.exceptions import Timeout, ConnectionError, HTTPError, JSONDecodeError

def safe_fetch(url):
    retries = 3
    fallback_value = {"status": "fallback", "data": None}
    
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=2)
            response.raise_for_status()
            return response.json()
            
        except (Timeout, ConnectionError, HTTPError, JSONDecodeError) as e:
            print(f"Fetch failed due to: {type(e).__name__} (Attempt {attempt + 1}/{retries})")
            if attempt < retries - 1:
                time.sleep(1)
            else:
                print("All retries failed. Returning fallback value.")
                return fallback_value
        except Exception as e:
            print(f"Unexpected error: {e}")
            return fallback_value

if __name__ == "__main__":    
    api_url = "https://official-joke-api.appspot.com/jokes/random"
    
    print("\n[Testing with Valid API URL]")
    joke_data = safe_fetch(api_url)
    print(f"Final Data: {joke_data}")
    
    print("\n[Testing with Invalid URL to force failure]")
    bad_url = "https://appspot.com"
    bad_data = safe_fetch(bad_url)
    print(f"Final Data: {bad_data}")
