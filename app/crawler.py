from urllib.parse import urljoin, urlparse, urldefrag
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from app.config import USER_AGENT

HEADERS = {"User-Agent": USER_AGENT}


def get_robots(url):
    parser = RobotFileParser()
    try:
        r = requests.get(urljoin(url, "/robots.txt"), headers=HEADERS, timeout=20)
        parser.parse(r.text.splitlines() if r.ok else [])
    except requests.RequestException:
        parser.parse([])
    return parser


def crawl(start_url, max_pages=20):
    robots = get_robots(start_url)
    queue, seen, pages, host = [start_url], {start_url}, [], None
    while queue and len(pages) < max_pages:
        url = queue.pop(0)
        if not robots.can_fetch(USER_AGENT, url):
            continue
        try:
            r = requests.get(url, headers=HEADERS, timeout=20)
        except requests.RequestException as e:
            pages.append({"url": url, "status": 0, "html": "", "robots_header": "", "error": str(e)})
            continue
        host = host or urlparse(r.url).netloc
        if urlparse(r.url).netloc != host or "html" not in r.headers.get("content-type", ""):
            continue
        pages.append({"url": r.url, "status": r.status_code, "html": r.text,
                      "robots_header": r.headers.get("x-robots-tag", "")})
        for a in BeautifulSoup(r.text, "html.parser").find_all("a", href=True):
            link = urldefrag(urljoin(r.url, a["href"]))[0]
            if urlparse(link).netloc == host and link not in seen:
                seen.add(link)
                queue.append(link)
    return pages
