from config import GEMINI_API_KEY, GEMINI_MODEL

def _local_report(symbol: str, market_summary: str, news_items: list[dict]) -> str:
    if "DEMO DATA" in market_summary:
        data_note = "**Data limitation:** Price series is simulated demo data, not a live quote."
    else:
        data_note = "**Data source:** Historical prices retrieved from Yahoo Finance; values may be delayed or incomplete."
    if news_items:
        sentiments = [x.get("sentiment", "Neutral") for x in news_items]
        counts = {s: sentiments.count(s) for s in ["Positive", "Neutral", "Negative"]}
        news_note = f"News sentiment snapshot: {counts['Positive']} positive, {counts['Neutral']} neutral, {counts['Negative']} negative items."
        headlines = "\n".join([f"- {x['title']} ({x.get('sentiment', 'Unscored')})" for x in news_items[:5]])
    else:
        news_note = "No live news was retrieved. Configure TAVILY_API_KEY to enable news search."
        headlines = "- No news items available."
    return f"""### Executive summary
Research snapshot for **{symbol}**.

### Market data
{market_summary}

{data_note}

### News review
{news_note}

{headlines}

### Interpretation
This is a descriptive research snapshot, not a forecast. Review company filings, business fundamentals, valuation, and broader market conditions before drawing conclusions.

### Limitations
- News coverage depends on the configured search provider.
- Sentiment scoring is a lightweight text polarity baseline and can misread financial context.
- Historical price movement does not predict future returns.
"""

def run_research(symbol: str, market_summary: str, news_items: list[dict], market_rows=None) -> dict:
    """LangGraph workflow with a safe local fallback when no LLM key is configured."""
    if GEMINI_API_KEY:
        try:
            from langgraph.graph import StateGraph, END
            from typing import TypedDict, Any
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import HumanMessage, SystemMessage

            class ResearchState(TypedDict, total=False):
                symbol: str
                market_summary: str
                news_items: list
                report: str

            def analyst_node(state: ResearchState):
                llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, temperature=0, google_api_key=GEMINI_API_KEY)
                news_text = "\n".join(
                    f"- {n.get('title')}: {n.get('summary')} [sentiment: {n.get('sentiment')}]" for n in state["news_items"][:8]
                ) or "No news retrieved."
                messages = [
                    SystemMessage(content="You are a cautious market research assistant. Do not give buy/sell advice or fabricate facts. Clearly distinguish missing data, demo data, and sourced data. Explain uncertainty."),
                    HumanMessage(content=f"Prepare a concise research report for {state['symbol']}.\nMarket: {state['market_summary']}\nNews:\n{news_text}\nUse sections: Summary, Market data, News and sentiment, Risks and limitations.")
                ]
                return {"report": llm.invoke(messages).content}

            graph = StateGraph(ResearchState)
            graph.add_node("analyst", analyst_node)
            graph.set_entry_point("analyst")
            graph.add_edge("analyst", END)
            app = graph.compile()
            output = app.invoke({"symbol": symbol, "market_summary": market_summary, "news_items": news_items})
            return {"report": output["report"], "mode": f"LangGraph + {GEMINI_MODEL}"}
        except Exception as exc:
            fallback = _local_report(symbol, market_summary, news_items)
            return {"report": fallback + f"\n\nLLM fallback reason: {type(exc).__name__}", "mode": "Local fallback"}
    return {"report": _local_report(symbol, market_summary, news_items), "mode": "Local demo (no GEMINI key)"}
