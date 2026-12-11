import streamlit as st
import plotly.express as px
from agents.workflow import run_research
from data.market_data import get_market_data, DEMO_SYMBOLS
from data.news_data import get_company_news
from config import APP_NAME
from utils.pdf_report import create_pdf_report

st.set_page_config(page_title=APP_NAME, page_icon="📊", layout="wide")
st.title("📊 LLM Market Agent")
st.caption("AI-powered market research dashboard • Educational use only; not investment advice")

with st.sidebar:
    st.header("Research settings")
    symbol = st.text_input("Ticker symbol", "RELIANCE.NS").strip().upper()
    period = st.selectbox("Historical period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
    frequency_label = st.selectbox("Analysis frequency", ["Daily", "Weekly", "Monthly"])
    interval = {"Daily": "1d", "Weekly": "1wk", "Monthly": "1mo"}[frequency_label]
    st.caption("Examples: RELIANCE.NS, TCS.NS, INFY.NS, AAPL, MSFT")
    run = st.button("Run market research", type="primary", use_container_width=True)

if run:
    if not symbol:
        st.error("Please enter a ticker symbol.")
    else:
        with st.spinner("Collecting historical data, news and preparing the research report..."):
            market = get_market_data(symbol, period, interval)
            news = get_company_news(symbol)
            result = run_research(
                symbol=symbol,
                market_summary=market["summary"],
                news_items=news,
                market_rows=market["data"],
            )
        st.session_state["market"] = market
        st.session_state["news"] = news
        st.session_state["result"] = result
        st.session_state["symbol"] = symbol
        st.session_state["frequency"] = frequency_label

if "result" not in st.session_state:
    st.info("Enter a ticker and click Run market research. Demo mode works without API keys.")
    st.subheader("Try these symbols")
    st.write(", ".join(DEMO_SYMBOLS))
else:
    market = st.session_state["market"]
    news = st.session_state["news"]
    result = st.session_state["result"]
    symbol = st.session_state["symbol"]
    frequency_label = st.session_state.get("frequency", "Daily")

    if market.get("is_demo"):
        st.warning("DEMO DATA: these are simulated sample prices, not real market prices. Check the data source before using any figures.")

    a, b, c = st.columns(3)
    a.metric("Latest available close", f"{market['latest_close']:,.2f}" if market["latest_close"] is not None else "N/A")
    b.metric("Change over selected period", f"{market['change_pct']:+.2f}%" if market["change_pct"] is not None else "N/A")
    c.metric("Data source", market["source"])

    st.subheader(f"{symbol} — {frequency_label} price history")
    if not market["data"].empty:
        chart = px.line(market["data"], x="Date", y="Close", title=f"Closing price ({frequency_label.lower()} interval)")
        st.plotly_chart(chart, use_container_width=True)
    else:
        st.warning("No price history available for this symbol.")

    left, right = st.columns(2)
    with left:
        st.subheader("News & sentiment")
        if news:
            for item in news[:8]:
                st.markdown(f"**{item['title']}**")
                st.caption(f"{item.get('published', 'Date unavailable')} · {item.get('source', 'Source unavailable')} · Sentiment: {item.get('sentiment', 'Unscored')}")
                if item.get("url"):
                    st.markdown(f"[Open source]({item['url']})")
                st.write(item.get("summary", ""))
                st.divider()
        else:
            st.info("No news results found. Add TAVILY_API_KEY to .env for optional web news search.")
    with right:
        st.subheader("AI research report")
        st.markdown(result["report"])
        st.caption(f"Generated using: {result['mode']}")

    st.subheader("Research data")
    st.dataframe(market["data"].tail(30), use_container_width=True)
    csv_data = market["data"].to_csv(index=False).encode("utf-8")
    safe_symbol = symbol.replace(".", "_")
    st.download_button("Download market data CSV", csv_data, file_name=f"{safe_symbol}_{frequency_label.lower()}_market_data.csv", mime="text/csv")

    pdf_data = create_pdf_report(
        f"{symbol} {frequency_label} Market Research Report",
        result["report"],
        {
            "Ticker": symbol,
            "Frequency": frequency_label,
            "Selected period": period,
            "Data source": market["source"],
            "Latest available close": market["latest_close"],
            "Period change (%)": f"{market['change_pct']:.2f}" if market["change_pct"] is not None else "N/A",
            "Report mode": result["mode"],
        },
    )
    st.download_button("Download research report PDF", pdf_data, file_name=f"{safe_symbol}_{frequency_label.lower()}_research_report.pdf", mime="application/pdf")
