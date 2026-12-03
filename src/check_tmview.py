
import os
import requests
from datetime import datetime, timezone

# 1. Read proxy configuration from environment
proxy_url = os.environ.get("PROXY_URL")

if not proxy_url:
    raise SystemExit(
        "PROXY_URL is not set. Configure it in PowerShell first."
    )

proxies = {
    "http": proxy_url,
    "https": proxy_url
}

# 2. TMview search endpoint discovered in browser Network tab
URL = (
    "https://www.tmdn.org/tmview/api/search/results"
    "?translate=true"
)

# 3. Request headers
HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json; charset=utf-8",
    "Origin": "https://www.tmdn.org",
    "Referer": "https://www.tmdn.org/tmview/",
    "User-Agent": (
        "Mozilla/5.0 (compatible; "
        "ClawTakeHome/1.0; "
        "+mailto:YOUR_EMAIL@example.com)"
    )
}

# 4. Search payload
PAYLOAD = {
    "page": "1",
    "pageSize": "30",
    "criteria": "C",
    "basicSearch": "nike",
    "newPage": True,
    "fields": [
        "ST13",
        "markImageURI",
        "tmName",
        "tmOffice",
        "applicationNumber",
        "applicationDate",
        "tradeMarkStatus",
        "niceClass",
        "applicantName"
    ]
}


def fetch_tmview():

    print("=" * 45)
    print("TMVIEW LIVE SEARCH TEST")
    print("=" * 45)

    print("Proxy configured:", bool(proxy_url))
    print("Search term:", PAYLOAD["basicSearch"])
    print("Page:", PAYLOAD["page"])

    try:
        response = requests.post(
            URL,
            json=PAYLOAD,
            headers=HEADERS,
            proxies=proxies,
            timeout=30
        )

        print("\n--- RESPONSE DETAILS ---")
        print("HTTP Status:", response.status_code)
        print(
            "Content-Type:",
            response.headers.get("Content-Type")
        )
        print("Response length:", len(response.text))
        print(
            "Fetched at:",
            datetime.now(timezone.utc).isoformat()
        )

        # Do not assume HTTP 200 means successful JSON.
        if not response.text.strip():
            print("\nERROR: Empty response.")
            return

        content_type = (
            response.headers.get("Content-Type") or ""
        ).lower()

        if "json" not in content_type:
            print("\nTMview did not return JSON.")
            print("Response preview:")
            print(response.text[:500])
            return

        try:
            data = response.json()
        except requests.exceptions.JSONDecodeError:
            print("\nERROR: Invalid JSON response.")
            print(response.text[:500])
            return

        # 5. Validate the expected response structure
        trademarks = data.get("tradeMarks", [])

        print("\n--- SEARCH RESULTS ---")
        print("Total results:", data.get("totalResults"))
        print("Total pages:", data.get("totalPages"))
        print("Current page:", data.get("page"))
        print("Records received:", len(trademarks))

        # 6. Display a sample result
        if trademarks:
            first = trademarks[0]

            print("\n--- FIRST TRADEMARK ---")
            print("Name:", first.get("tmName"))
            print("Office:", first.get("tmOffice"))
            print("Status:", first.get("tradeMarkStatus"))
            print(
                "Application number:",
                first.get("applicationNumber")
            )
            print("Nice classes:", first.get("niceClass", []))
            print(
                "Applicant:",
                first.get("applicantName", [])
            )
            print("ST13:", first.get("ST13"))

            print(
                "\nSource URL:",
                "https://www.tmdn.org/tmdsviewcdc/"
                "trademark/data/"
                + str(first.get("ST13", ""))
            )

        print("\nJSON response parsed successfully.")

    except requests.exceptions.Timeout:
        print("\nERROR: Request timed out.")

    except requests.exceptions.ProxyError:
        print("\nERROR: Webshare proxy connection failed.")

    except requests.exceptions.RequestException as error:
        print("\nERROR:", type(error).__name__)


if __name__ == "__main__":
    fetch_tmview()
