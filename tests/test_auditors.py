from urllib.robotparser import RobotFileParser

from app.auditors import audit_bots, audit_page


def test_missing_title_is_reported():
    page = {"url": "https://x.test", "status": 200, "html": "<h1>Hi</h1>", "robots_header": ""}
    assert "Missing title" in [i["issue"] for i in audit_page(page)]


def test_blocked_ai_bot_is_reported():
    robots = RobotFileParser()
    robots.parse(["User-agent: OAI-SearchBot", "Disallow: /"])
    assert len(audit_bots("https://x.test/", robots)) == 1
