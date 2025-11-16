import requests
import random

# Get a list of proxies from proxyscrape (no API key needed)
def get_proxies():
    try:
        proxy_url = "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all"
        response = requests.get(proxy_url)
        proxies = response.text.strip().split("\n")
        return proxies
    except Exception as e:
        print("Failed to get proxies:", e)
        return []

# Use proxies to fetch data automatically
def fetch_data_with_proxy(url):
    proxies = get_proxies()
    random.shuffle(proxies)

    for proxy in proxies:
        proxy = proxy.strip()
        if not proxy:
            continue
        proxy_dict = {"http": f"http://{proxy}", "https": f"http://{proxy}"}
        try:
            print(f"Trying proxy: {proxy}")
            response = requests.get(url, proxies=proxy_dict, timeout=5)
            if response.status_code == 200:
                print("Success with proxy:", proxy)
                print(response.text)
                return response.text
        except Exception as e:
            print(f"Proxy failed: {proxy} -> {e}")
    print("All proxies failed.")
    return None

# ---- Test it ----
url = "https://httpbin.org/ip"
result = fetch_data_with_proxy(url)
if result:
    print("✅ Proxy worked successfully!")
else:
    print("❌ All proxies failed.")
