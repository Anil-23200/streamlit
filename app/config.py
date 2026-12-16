import os
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("MODEL", "claude-sonnet-5-5")
USER_AGENT = "SeoAgentBot/0.1"
