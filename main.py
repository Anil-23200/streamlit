import argparse
import json
from datetime import datetime
from pathlib import Path

from app.service import audit_site


def main():
    p = argparse.ArgumentParser(description="SEO / AIO / GEO agent")
    p.add_argument("command", choices=["audit", "agent"])
    p.add_argument("url", help="full URL, including https://")
    p.add_argument("--brand", help="brand name (required for agent)")
    args = p.parse_args()

    if args.command == "audit":
        report, ext = json.dumps(audit_site(args.url), indent=2), "json"
    else:
        if not args.brand:
            p.error("--brand is required for agent")
        from app.agent import run_agent
        report, ext = run_agent(args.url, args.brand), "md"

    Path("reports").mkdir(exist_ok=True)
    path = Path("reports") / f"{datetime.now():%Y%m%d-%H%M%S}.{ext}"
    path.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nSaved to {path}")


if __name__ == "__main__":
    main()
