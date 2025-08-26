import os
import requests
from dotenv import load_dotenv

# Load ACCESS_KEY from .env

load_dotenv()
ACCESS_KEY = os.getenv("ACCESS_KEY")

# ACCESS_KEY = "58a8c967015ccb6333afb16c733f4042"

# The URL you want to query
BASE_URL = "https://api.aviationstack.com/v1/flights"  # replace with your actual URL

def main():
    if not ACCESS_KEY:
        raise ValueError("Missing ACCESS_KEY in environment (.env file).")

    params = {
        "access_key": ACCESS_KEY
        # Add other query params here if needed
    }

    resp = requests.get(BASE_URL, params=params, timeout=20)
    if resp.status_code != 200:
        print(f"Error {resp.status_code}: {resp.text}")
    else:
        print(resp.json())  # Pretty-print if needed

if __name__ == "__main__":
    main()


