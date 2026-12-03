
import os
import requests

proxy_url = os.environ.get("PROXY_URL")

if not proxy_url:
    raise SystemExit("PROXY_URL is not configured.")

proxies = {
    "http": proxy_url,
    "https": proxy_url
}

url = "https://api.ipify.org"

try:
    response = requests.get(
        url,
        proxies=proxies,
        timeout=20
    )

    print("Status:", response.status_code)
    print("Your public IP (through configured proxy):", response.text.strip())

except requests.exceptions.ProxyError:
    print("Proxy connection failed.")

except requests.exceptions.RequestException as error:
    print("Request failed:", type(error).__name__)
