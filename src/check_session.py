import os
import time
import requests

proxy_url = os.environ.get("PROXY_URL")
if not proxy_url:
    raise SystemExit("PROXY_URL is not set.")

PAGE_URL = "https://www.tmdn.org/tmview/"
API_URL = "https://www.tmdn.org/tmview/api/search/results?translate=true"
UA = "Mozilla/5.0 (compatible; ClawTakeHome/1.0; +mailto:np6261681@gmail.com)"

PAYLOAD = {
    "page": "1", "pageSize": "30", "criteria": "C", "basicSearch": "nike",
    "newPage": True,
    "fields": ["ST13", "markImageURI", "tmName", "tmOffice", "applicationNumber",
               "applicationDate", "tradeMarkStatus", "niceClass", "applicantName"],
}

session = requests.Session()
session.proxies.update({"http": proxy_url, "https": proxy_url})
session.headers.update({"User-Agent": UA})

try:
    # Step 1: visit the public page once, like a browser would.
    page = session.get(PAGE_URL, headers={"Accept": "text/html"}, timeout=30)
    print("PAGE status:", page.status_code, "| length:", len(page.text))
    print("PAGE rejected:", "Request Rejected" in page.text)
    print("Cookie names set by server:", list(session.cookies.keys()))

    if page.status_code != 200 or "Request Rejected" in page.text:
        raise SystemExit("Page visit was rejected, so stopping without the POST.")

    time.sleep(2)  # small delay

    # Step 2: the same search POST as before, using the same session.
    response = session.post(
        API_URL,
        json=PAYLOAD,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json; charset=utf-8",
            "Origin": "https://www.tmdn.org",
            "Referer": PAGE_URL,
        },
        timeout=30,
    )
    print("API status:", response.status_code)
    print("API content-type:", response.headers.get("Content-Type"))
    if "json" in (response.headers.get("Content-Type") or "").lower():
        data = response.json()
        print("totalResults:", data.get("totalResults"))
        print("records:", len(data.get("tradeMarks", [])))
    else:
        print("Not JSON. Preview:", response.text[:200])
except requests.exceptions.RequestException as error:
    print("Failed:", type(error).__name__)