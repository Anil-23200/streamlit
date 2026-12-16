# SEO / AIO / GEO agent (starter)

Setup:
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env           # Windows: copy .env.example .env

Run:
    python -m streamlit run ui.py                                # web dashboard
    python main.py audit https://yoursite.com                    # no API key needed
    python main.py agent https://yoursite.com --brand "YourBrand"  # uses paid API
    python -m pytest

Edit questions.txt before running the agent. Reports are saved in reports/.
Only crawl sites you own or have permission to audit.
