from pathlib import Path
from urllib.parse import urlparse

from app.config import MODEL

SEARCH = {"type": "web_search_20250305", "name": "web_search", "max_uses": 3}


def ask(client, question):
    messages = [{"role": "user", "content": question}]
    blocks = []
    for _ in range(3):
        r = client.messages.create(model=MODEL, max_tokens=4000, messages=messages, tools=[SEARCH])
        blocks += r.content
        if r.stop_reason != "pause_turn":
            break
        messages.append({"role": "assistant", "content": r.content})
    text = "".join(b.text for b in blocks if b.type == "text")
    urls = {c.url for b in blocks if b.type == "text"
            for c in (b.citations or []) if getattr(c, "url", None)}
    return text, sorted(urls)


def check_visibility(client, brand, domain, runs=1):
    lines = Path("questions.txt").read_text(encoding="utf-8").splitlines()
    questions = [q.strip() for q in lines if q.strip() and not q.startswith("#")]
    domain = domain.removeprefix("www.")
    results = []
    for q in questions[:20]:
        for _ in range(runs):
            text, urls = ask(client, q)
            hosts = [urlparse(u).netloc.removeprefix("www.") for u in urls]
            results.append({
                "question": q,
                "mentioned": brand.lower() in text.lower(),
                "cited": any(h == domain or h.endswith("." + domain) for h in hosts),
                "sources": urls[:8],
            })
    return results
