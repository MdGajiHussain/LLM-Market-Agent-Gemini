import os
from dotenv import load_dotenv

load_dotenv()

def _secret(name: str, default: str = "") -> str:
    """Read Streamlit Cloud secrets first, then local environment variables."""
    try:
        import streamlit as st
        value = st.secrets.get(name, default)
    except Exception:
        value = os.getenv(name, default)
    return str(value).strip()

APP_NAME = "LLM Market Agent"
GEMINI_API_KEY = _secret("GEMINI_API_KEY")
GEMINI_MODEL = _secret("GEMINI_MODEL", "gemini-2.5-flash")
TAVILY_API_KEY = _secret("TAVILY_API_KEY")
