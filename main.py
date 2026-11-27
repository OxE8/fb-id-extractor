#!/usr/bin/env python3



import re
import sys
import requests

HEADERS = {
    "user-agent": (
        "mozilla/5.0 (windows nt 10.0; win64; x64) "
        "applewebkit/537.36 (khtml, like gecko) "
        "chrome/124.0.0.0 safari/537.36"
    ),
    "accept-language": "en-us,en;q=0.9",
}

PATTERNS = [
    r'"userID":"(\d+)"',
    r'"profile_id":(\d+)',
    r'profile\.php\?id=(\d+)',
    r'"actor_id":"(\d+)"',
    r'"page_id":"(\d+)"',
    r'"group_id":"(\d+)"',
    r'"fbid":"(\d+)"',
]


def extract_id(url: str) -> str | None:
    m = re.search(r'[?&]id=(\d+)', url)
    if m:
        return m.group(1)

    try:
        r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
    except requests.RequestException as e:
        print(f"request failed: {e}", file=sys.stderr)
        return None

    html = r.text
    for pat in PATTERNS:
        m = re.search(pat, html)
        if m:
            return m.group(1)

    if "://www." in url:
        mob = url.replace("://www.", "://m.", 1)
        try:
            r2 = requests.get(mob, headers=HEADERS, timeout=15, allow_redirects=True)
            for pat in PATTERNS:
                m = re.search(pat, r2.text)
                if m:
                    return m.group(1)
        except requests.RequestException:
            pass

    return None


def main():
    if len(sys.argv) < 2:
        print("usage: python fb_id.py <facebook-url>")
        sys.exit(1)

    url = sys.argv[1].strip()
    fid = extract_id(url)
    if fid:
        print(fid)
    else:
        print("could not extract id — page may require login", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()