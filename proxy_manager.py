import os
import requests
from dotenv import load_dotenv

# Load the API key from the .env file
load_dotenv()

API_KEY = os.getenv('97LbmyNFXqgpZAJGCU6t5f85PZnjy6QQdfucvxPG1Fqs')  # Get the API key from the .env file

def get_proxy():
    """
    Fetch a random proxy from Proxifly API.
    Returns a dict like: {'http': 'http://IP:PORT', 'https': 'https://IP:PORT'}
    """
    try:
        # Send request to Proxifly's API to fetch a proxy
        url = f"https://api.proxifly.io/v1/proxy?auth={97LbmyNFXqgpZAJGCU6t5f85PZnjy6QQdfucvxPG1Fqs}&protocol=https&country=US"  # Modify country if needed
        resp = requests.get(url, timeout=5)

        # Parse the response to get proxy details
        data = resp.json()
        ip = data.get("ip")
        port = data.get("port")
        protocol = data.get("protocol", "http")
        proxy_str = f"{protocol}://{ip}:{port}"

        return {"http": proxy_str, "https": proxy_str}

    except Exception as e:
        print("Failed to get proxy:", e)
        return None
