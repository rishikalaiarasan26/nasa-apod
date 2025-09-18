import os, re
from datetime import date
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_KEY = "70VHMvXgpuhM9Asn1pGEVdQtGQE0xZY8I2aTv1Z9"
URL = "https://api.nasa.gov/planetary/apod"

def safe_name(s: str) -> str:
    # make a filesystem-safe filename
    return re.sub(r'[^-\w\s\(\)\._]', '', s).strip().replace(' ', '_')

def session_with_retries():
    s = requests.Session()
    s.headers.update({"User-Agent": "Rishi-APOD-Script/1.0"})
    retries = Retry(total=3, connect=3, read=3, backoff_factor=0.5, status_forcelist=[429,500,502,503,504], allowed_methods=["GET"])
    s.mount("https://", HTTPAdapter(max_retries=retries))
    return s

def main():
    params = {
        "api_key": API_KEY,
        "date": date.today().isoformat(),  # pin to today explicitly
        "thumbs": True                     # get thumbnail for video days
    }

    s = session_with_retries()
    r = s.get(URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()

    title = data.get("title") or "APOD"
    explanation = data.get("explanation") or ""
    media_type = data.get("media_type")
    img_url = data.get("hdurl") or data.get("url") or data.get("thumbnail_url")

    print(f"Title: {title}\n")
    print(f"Media type: {media_type}")
    print(f"Image URL: {img_url}\n")
    print(f"Explanation: {explanation[:300]}...\n")

    if not img_url:
        print("No downloadable image/thumbnail for today (likely an embedded video without a thumb).")
        return

    # choose extension
    ext = ".jpg"
    if ".png" in img_url.lower(): ext = ".png"
    if ".gif" in img_url.lower(): ext = ".gif"

    fname = f"APOD_{params['date']}_{safe_name(title)}{ext}"
    img = s.get(img_url, timeout=30)
    img.raise_for_status()

    with open(fname, "wb") as f:
        f.write(img.content)

    print("Saved image as:", os.path.abspath(fname))

if __name__ == "__main__":
    main()




