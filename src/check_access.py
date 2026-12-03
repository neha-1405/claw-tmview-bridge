import requests

# Standard "compatible" format used by legitimate crawlers.
# Still honest: it names the client and gives a contact.
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ClawTakeHome/1.0; +mailto:your.email@example.com)"
}

try:
    response = requests.get(
        "https://www.tmdn.org/robots.txt",
        headers=HEADERS,
        timeout=15,
    )
    print("Status:", response.status_code)
    print("Content-Type:", response.headers.get("Content-Type"))
    print(response.text[:1500])
except requests.exceptions.RequestException as error:
    print("Failed:", type(error).__name__)