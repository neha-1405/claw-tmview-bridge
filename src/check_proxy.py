import os
import time
import requests

proxy_url = os.environ.get("PROXY_URL")
if not proxy_url:
    raise SystemExit("PROXY_URL is not set.")

proxies = {"http": proxy_url, "https": proxy_url}

for attempt in range(1, 3):
    response = requests.get(
        "https://api.ipify.org?format=json",
        proxies=proxies,
        timeout=20,
    )
    print(f"Request {attempt}: status {response.status_code}, exit IP {response.json().get('ip')}")
    time.sleep(3)  # small delay, as the brief requires