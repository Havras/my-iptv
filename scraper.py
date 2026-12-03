import re
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://live.viks.tv"
CHANNELS = [
    ("ТВ-3", "https://live.viks.tv/tv3/"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Referer": BASE_URL + "/",
}

def extract_m3u8(page_url):
    try:
        resp = requests.get(page_url, headers=HEADERS, timeout=15)
        match = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', resp.text)
        if match:
            return match.group(1)

        soup = BeautifulSoup(resp.text, "html.parser")
        iframe = soup.find("iframe")
        if iframe and iframe.get("src"):
            iframe_url = iframe["src"]
            if iframe_url.startswith("//"):
                iframe_url = "https:" + iframe_url
            ir = requests.get(iframe_url, headers={"User-Agent": HEADERS["User-Agent"], "Referer": page_url}, timeout=15)
            imatch = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', ir.text)
            if imatch:
                return imatch.group(1)
    except Exception as e:
        print(f"Ошибка для {page_url}: {e}")
    return None

lines = ["#EXTM3U"]
for name, url in CHANNELS:
    stream = extract_m3u8(url)
    if stream:
        lines.append(f'#EXTINF:-1 group-title="Общие",{name}')
        lines.append(f'#EXTVLCOPT:http-user-agent={HEADERS["User-Agent"]}')
        lines.append(f'#EXTVLCOPT:http-referrer={url}')
        lines.append(stream)

with open("playlist.m3u", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
