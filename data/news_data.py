from config import TAVILY_API_KEY
from utils.sentiment import score_sentiment

def get_company_news(symbol: str) -> list[dict]:
    """Optional live web news. Returns empty list if Tavily is not configured."""
    if not TAVILY_API_KEY:
        return []
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=TAVILY_API_KEY)
        response = client.search(query=f"{symbol} company latest news", topic="news",
                                 search_depth="basic", max_results=8)
        items = []
        for item in response.get("results", []):
            text = (item.get("title", "") + " " + item.get("content", ""))
            items.append({
                "title": item.get("title", "Untitled"),
                "summary": item.get("content", ""),
                "url": item.get("url", ""),
                "published": item.get("published_date", "Date unavailable"),
                "source": item.get("url", "").split("/")[2] if "://" in item.get("url", "") else "Web",
                "sentiment": score_sentiment(text)
            })
        return items
    except Exception:
        return []
