"""Generate a scheduled Daily, Weekly or Monthly market research report."""
import argparse
from datetime import datetime
from pathlib import Path

from data.market_data import get_market_data
from data.news_data import get_company_news
from agents.workflow import run_research
from utils.pdf_report import create_pdf_report

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
FREQUENCIES = {
    "daily": ("1d", "1y"),
    "weekly": ("1wk", "5y"),
    "monthly": ("1mo", "5y"),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frequency", choices=FREQUENCIES, default="daily")
    args = parser.parse_args()
    interval, period = FREQUENCIES[args.frequency]
    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    output_dir = Path("reports") / args.frequency
    output_dir.mkdir(parents=True, exist_ok=True)

    for symbol in SYMBOLS:
        print(f"Generating {args.frequency} report for {symbol}...")
        market = get_market_data(symbol, period=period, interval=interval)
        news = get_company_news(symbol)
        result = run_research(
            symbol=symbol,
            market_summary=market["summary"],
            news_items=news,
            market_rows=market["data"],
        )
        note = "SIMULATED DEMO DATA — NOT REAL MARKET PRICES" if market.get("is_demo") else "Historical provider data; may be delayed or incomplete"
        report = f"""# {args.frequency.title()} Market Research Report

Generated: {timestamp}
Ticker: {symbol}
Frequency: {args.frequency.title()}
Data source: {market['source']}
Data quality note: {note}
Latest available close: {market['latest_close']}
Selected-period change: {market['change_pct']:.2f}%

## AI Research

{result['report']}
"""
        safe_symbol = symbol.replace(".", "_")
        stem = f"{safe_symbol}_{args.frequency}_{datetime.now().strftime('%Y%m%d')}"
        (output_dir / f"{stem}.md").write_text(report, encoding="utf-8")
        market["data"].to_csv(output_dir / f"{stem}.csv", index=False)
        pdf = create_pdf_report(
            f"{symbol} {args.frequency.title()} Market Research",
            report,
            {"Ticker": symbol, "Frequency": args.frequency.title(), "Data source": market["source"], "Report mode": result["mode"]},
        )
        (output_dir / f"{stem}.pdf").write_bytes(pdf)
        print(f"Saved {stem}.md, .csv and .pdf")


if __name__ == "__main__":
    main()
