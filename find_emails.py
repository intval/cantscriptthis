import re
import sys
import json
from pathlib import Path
from urllib.parse import urlparse
import requests
from requests.exceptions import SSLError, RequestException

SITES_FILE = Path('sites_unique.txt')
OUTPUT_FILE = Path('emails.json')
USER_AGENT = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36'
EMAIL_REGEX = re.compile(r'[\w\.-]+@[\w\.-]+\.[A-Za-z]{2,}')

def fetch_url(session, url):
    try:
        return session.get(url, timeout=20)
    except SSLError:
        return session.get(url, timeout=20, verify=False)

def extract_emails(text):
    return sorted(set(match.strip('.,;:') for match in EMAIL_REGEX.findall(text)))

def main():
    if not SITES_FILE.exists():
        print(f"Missing {SITES_FILE}", file=sys.stderr)
        sys.exit(1)

    with SITES_FILE.open() as fh:
        sites = [line.strip() for line in fh if line.strip()]

    session = requests.Session()
    session.headers.update({'User-Agent': USER_AGENT})

    results = []
    for url in sites:
        print(f"Processing {url}...", file=sys.stderr)
        try:
            resp = fetch_url(session, url)
            resp.raise_for_status()
            content = resp.text
            emails = extract_emails(content)
            results.append({
                'website': url,
                'status': 'ok',
                'emails': emails,
                'http_status': resp.status_code,
            })
        except RequestException as exc:
            results.append({
                'website': url,
                'status': 'error',
                'error': str(exc),
                'emails': [],
            })

    OUTPUT_FILE.write_text(json.dumps(results, indent=2))
    print(f"Wrote {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
