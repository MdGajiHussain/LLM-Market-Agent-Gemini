# LLM Market Agent

An educational market-research dashboard combining Python, historical market data, sentiment scoring, optional web news, and an optional LangGraph + OpenAI research workflow.

## Features
- Daily, weekly and monthly historical price intervals
- Selectable historical periods (1 month to 5 years)
- Yahoo Finance historical data with clearly labelled simulated demo fallback
- Optional Tavily company-news search and baseline sentiment scoring
- Optional LangGraph + OpenAI research report generation
- Streamlit dashboard with interactive price chart
- CSV download for market data and PDF download for research reports
- Scheduled daily, weekly and monthly report generation with GitHub Actions
- Scheduled report artifacts in Markdown, CSV and PDF formats

## Requirements
- Python 3.10 or newer (Python 3.11/3.12 recommended)
- Internet connection for package installation and external data
- API keys are optional; demo mode works without keys

## Run locally (Windows / VS Code)
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt and run `.venv\\Scripts\\activate.bat`.

## Run locally (macOS / Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Generate reports manually
```bash
python generate_report.py --frequency daily
python generate_report.py --frequency weekly
python generate_report.py --frequency monthly
```
Files are written under `reports/<frequency>/` as Markdown, CSV and PDF.

## Optional API setup
Add these to `.env`:
- `OPENAI_API_KEY` for LangGraph + OpenAI report generation
- `OPENAI_MODEL` (optional; defaults to `gpt-4o-mini`)
- `TAVILY_API_KEY` for optional news retrieval

Never commit `.env` or publish API keys. `.gitignore` excludes `.env`.

## Enable automatic reports with GitHub Actions
1. Push this project to a GitHub repository.
2. In the repository, open Settings → Secrets and variables → Actions.
3. Add `OPENAI_API_KEY` and optionally `TAVILY_API_KEY` as repository secrets.
4. Ensure GitHub Actions is enabled. The workflow runs daily on weekdays, weekly on Mondays, and monthly on the first day of the month. You can also run it manually from Actions and choose a frequency.
5. Download generated files from the workflow run's Artifacts section. Artifacts are retained for 30 days by this workflow.

GitHub scheduled jobs use UTC. The configured schedules correspond to 09:00 IST weekday, 09:15 IST Monday, and 09:30 IST on the first calendar day of the month. GitHub may delay scheduled runs during busy periods. The workflow stores downloadable artifacts; it does not automatically email or publish reports.

## Data and limitations
- Yahoo Finance data is historical and may be delayed, incomplete, unavailable, or subject to provider limitations. It is not guaranteed real-time/intraday data.
- If retrieval fails, the application uses simulated sample prices and labels them as demo data. Never interpret demo prices as actual market values.
- Weekly/monthly intervals are provider aggregates, not a prediction.
- Sentiment is a lightweight text-polarity baseline and can misread financial context.
- AI output can be inaccurate; verify important claims against primary sources.
- This project is educational and is not investment advice.

## Project layout
- `app.py`: Streamlit dashboard and downloads
- `agents/workflow.py`: LangGraph workflow and local fallback
- `data/market_data.py`: daily/weekly/monthly historical data retrieval
- `data/news_data.py`: optional Tavily news ingestion
- `utils/sentiment.py`: baseline sentiment analysis
- `utils/pdf_report.py`: PDF generation
- `generate_report.py`: scheduled/manual report generator
- `.github/workflows/market-reports.yml`: automation schedule
