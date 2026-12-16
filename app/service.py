from app.auditors import audit_bots, audit_page
from app.crawler import crawl, get_robots


def audit_site(url, max_pages=20, limit=100):
    pages = crawl(url, max_pages)
    issues = audit_bots(url, get_robots(url))
    for page in pages:
        issues += audit_page(page)
    return {"pages_checked": len(pages), "issue_count": len(issues), "issues": issues[:limit]}
