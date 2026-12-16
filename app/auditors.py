from bs4 import BeautifulSoup

AI_SEARCH_BOTS = ["OAI-SearchBot", "PerplexityBot", "Claude-SearchBot"]


def issue(area, url, text, evidence=""):
    return {"area": area, "url": url, "issue": text, "evidence": str(evidence)[:200]}


def audit_page(page):
    url = page["url"]
    if page["status"] != 200:
        return [issue("SEO", url, "Page does not return 200", page["status"])]
    soup = BeautifulSoup(page["html"], "html.parser")
    found = []
    title = soup.title.get_text(strip=True) if soup.title else ""
    if not title:
        found.append(issue("SEO", url, "Missing title"))
    elif len(title) > 65:
        found.append(issue("SEO", url, "Title may be cut off in results", title))
    if not soup.find("meta", attrs={"name": "description"}):
        found.append(issue("SEO", url, "Missing meta description"))
    if not soup.find("h1"):
        found.append(issue("SEO", url, "Missing H1"))

    meta = soup.find("meta", attrs={"name": "robots"})
    rules = f"{meta.get('content', '') if meta else ''} {page['robots_header']}".lower()
    if "noindex" in rules:
        found.append(issue("SEO", url, "Page is set to noindex", rules))
    if "nosnippet" in rules or "max-snippet:0" in rules.replace(" ", ""):
        found.append(issue("AIO", url, "Snippets are blocked", rules))

    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    words = len(soup.get_text(" ", strip=True).split())
    if words < 250:
        found.append(issue("AIO", url, "Little text: review whether it answers the visitor", f"{words} words"))
    return found


def audit_bots(url, robots):
    return [issue("GEO", url, f"robots.txt blocks {bot}")
            for bot in AI_SEARCH_BOTS if not robots.can_fetch(bot, url)]
