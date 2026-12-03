
import os
from datetime import datetime, timezone

import requests
from fastapi import FastAPI, Query, HTTPException
from mangum import Mangum


app = FastAPI(
    title="TMview Live Data Bridge",
    description="API for searching public TMview trademark data",
    version="1.0.0"
)

TMVIEW_URL = (
    "https://www.tmdn.org/tmview/api/search/results?translate=true"
)

IP_URL = "https://api.ipify.org"


def get_proxy():
    proxy_url = os.getenv("PROXY_URL")

    if not proxy_url:
        return None

    return {
        "http": proxy_url,
        "https": proxy_url
    }


def get_egress_ip():
    try:
        response = requests.get(
            IP_URL,
            proxies=get_proxy(),
            timeout=15
        )
        response.raise_for_status()
        return response.text.strip()

    except requests.RequestException:
        return None


@app.get("/")
def home():
    return {
        "message": "TMview Live Data Bridge API",
        "health": "/health",
        "search": "/search?q=nike&page=1",
        "documentation": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "egress_ip": get_egress_ip()
    }


@app.get("/search")
def search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1)
):
    # Payload based on the second browser Network request
    payload = {
        "page": str(page),
        "pageSize": "30",
        "criteria": "C",
        "basicSearch": q,
        "fields": [
            "ST13",
            "applicantName",
            "applicantName",
            "tProtection",
            "markImageURI",
            "tmName",
            "tmOffice",
            "applicationNumber",
            "applicationDate",
            "tradeMarkStatus",
            "niceClass"
        ]
    }

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Origin": "https://www.tmdn.org",
        "Referer": "https://www.tmdn.org/tmview/",
        "User-Agent": "ClawTakeHome/1.0"
    }

    try:
        response = requests.post(
            TMVIEW_URL,
            json=payload,
            headers=headers,
            proxies=get_proxy(),
            timeout=30
        )

        content_type = response.headers.get("Content-Type", "")

        if response.status_code != 200 or "json" not in content_type.lower():
            raise HTTPException(
                status_code=502,
                detail={
                    "message": "TMview did not return JSON.",
                    "upstream_status": response.status_code,
                    "content_type": content_type,
                    "response_preview": response.text[:200]
                }
            )

        try:
            data = response.json()
        except ValueError:
            raise HTTPException(
                status_code=502,
                detail="TMview returned invalid JSON."
            )

        trademarks = data.get("tradeMarks", [])
        results = []

        for item in trademarks:
            st13 = item.get("ST13")
            applicants = item.get("applicantName") or []

            applicant = (
                ", ".join(applicants)
                if isinstance(applicants, list)
                else applicants
            )

            results.append({
                "name": item.get("tmName"),
                "office": item.get("tmOffice"),
                "status": item.get("tradeMarkStatus"),
                "application_number": item.get("applicationNumber"),
                "nice_classes": item.get("niceClass", []),
                "applicant": applicant,
                "application_date": item.get("applicationDate"),
                "st13": st13,
                "source_url": (
                    f"https://www.tmdn.org/tmdsviewcdc/trademark/data/{st13}"
                    if st13 else None
                )
            })

        return {
            "query": q,
            "page": page,
            "total_results": data.get("totalResults", 0),
            "count": len(results),
            "results": results,
            "egress_ip": get_egress_ip(),
            "fetched_live_at": datetime.now(timezone.utc).isoformat()
        }

    except HTTPException:
        raise

    except requests.exceptions.ProxyError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect through the configured proxy."
        )

    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="TMview request timed out."
        )

    except requests.exceptions.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"TMview connection failed: {type(error).__name__}"
        )


handler = Mangum(app)
