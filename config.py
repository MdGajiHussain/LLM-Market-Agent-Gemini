import os
from dotenv import load_dotenv

load_dotenv()
APP_NAME = "LLM Market Agent"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()
