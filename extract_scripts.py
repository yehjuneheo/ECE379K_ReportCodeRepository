from playwright.sync_api import sync_playwright
import requests
import json
import pandas as pd
import time
from urllib.parse import urlparse


CATEGORY_MAP = {
    # --- News ---
    "cnn.com": "news",
    "nytimes.com": "news",
    "espn.com": "news",
    "foxnews.com": "news",
    "bbc.com": "news",
    "reuters.com": "news",
    "bloomberg.com": "news",
    "cnbc.com": "news",
    "wsj.com": "news",

    # --- Retail ---
    "amazon.com": "retail",
    "walmart.com": "retail",
    "target.com": "retail",
    "bestbuy.com": "retail",
    "costco.com": "retail",
    "homedepot.com": "retail",
    "apple.com": "retail",
    "ebay.com": "retail",

    # --- Finance ---
    "chase.com": "finance",
    "bankofamerica.com": "finance",
    "paypal.com": "finance",
    "capitalone.com": "finance",
    "wellsfargo.com": "finance",
    "americanexpress.com": "finance",
    "goldmansachs.com": "finance",
    "coinbase.com": "finance",

    # --- Social / Tech Platforms ---
    "meta.com": "social",
    "twitter.com": "social",
    "x.com": "social",
    "youtube.com": "social",
    "instagram.com": "social",
    "linkedin.com": "social",
    "reddit.com": "social",
    "tiktok.com": "social",
    "netflix.com": "social",

    # --- Universities ---
    "utexas.edu": "university",
    "harvard.edu": "university",
    "stanford.edu": "university",
    "mit.edu": "university",
    "berkeley.edu": "university",
    "yale.edu": "university",
    "princeton.edu": "university",
}


def get_category(url):
    domain = urlparse(url).netloc.replace("www.", "")
    return CATEGORY_MAP.get(domain, "uncategorized")


def detect_cdn(ip, headers):
    ipinfo_url = f"https://ipinfo.io/{ip}/json"

    try:
        data = requests.get(ipinfo_url, timeout=5).json()
        org = data.get("org", "").lower()
    except:
        org = ""

    header_string = " ".join(f"{k}:{v}" for k, v in headers.items()).lower()

    if "cloudflare" in org or "cloudflare" in header_string or "cf-ray" in header_string:
        return "Cloudflare"

    if "akamai" in org or "akamai" in header_string or "x-ak-" in header_string:
        return "Akamai"

    if "fastly" in org or "varnish" in header_string:
        return "Fastly"

    if "amazon" in org or "cloudfront" in header_string or "x-amz-cf" in header_string:
        return "Amazon CloudFront"

    if "google" in org or "golfe" in header_string or "gws" in header_string:
        return "Google Global CDN"

    if "azure" in org or "x-azure-ref" in header_string:
        return "Azure CDN"

    if org:
        return org

    return "Unknown"



def extract_js_with_cdn(url):
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        def handle_response(response):
            if response.request.resource_type != "script":
                return

            remote = response.server_addr()
            headers = response.headers
            cdn = "Unknown"
            ip = None
            port = None

            if remote:
                ip = remote.get("ipAddress")
                port = remote.get("port")
                if ip:
                    cdn = detect_cdn(ip, headers)

            results.append({
                "website": url,
                "category": get_category(url),
                "script_url": response.url,
                "status": response.status,
                "ip": ip,
                "port": port,
                "cdn": cdn,
                "headers": json.dumps(headers)
            })

        page.on("response", handle_response)

        try:
            page.goto(url, timeout=60000, wait_until="domcontentloaded")
        except Exception as e:
            print(f"Warning for {url}: {e}")

        page.wait_for_timeout(6000)
        browser.close()

    return results

all_rows = []

with open("websites.txt") as f:
    for url in f.read().splitlines():
        print(f"\nScanning: {url}")
        rows = extract_js_with_cdn(url)
        all_rows.extend(rows)

df = pd.DataFrame(all_rows)
df.to_csv("scripts_with_cdn.csv", index=False)
