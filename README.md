# Market News Analyzer

A Python project that turns recent financial-news headlines into structured market signals using a local Ollama language model. It maps selected headlines to a small set of ticker symbols, fetches recent closing prices, calculates illustrative trade levels, and saves each run as JSON. An optional Streamlit dashboard displays saved analyses and backtests historical signals.

> **Disclaimer:** This is an experimental research and learning project, not financial advice or a trading system. It does not place trades. Signals can be wrong, ticker matching is rule-based, and market data may be delayed or incomplete. Do not use its output as the sole basis for investment decisions.

## Features

- Fetches recent headlines from the CNBC RSS feed (up to 24 hours old by default).
- Uses a local Ollama model to classify each headline as **BULLISH**, **BEARISH**, or **NEUTRAL**, with confidence and key catalysts.
- Matches headline keywords to a limited set of symbols, then retrieves recent closing prices through Yahoo Finance.
- Calculates example entry, target (5%), and stop (3%) levels in Python; neutral signals produce a `HOLD`.
- Saves analysis runs to timestamped JSON files under `outputs/`.
- Can send formatted alerts to Slack using an incoming webhook.
- Includes an optional dashboard and historical signal backtest.

## Requirements

- Python 3.10 or newer
- [Ollama](https://ollama.com/) installed and running
- An Ollama model pulled locally (the default is `mistral`)
- Internet access for the RSS feed and Yahoo Finance data

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/Manikantan09/market-news-analyzer.git
cd market-news-analyzer
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install the core dependencies and download the default model:

```bash
python -m pip install -r requirements.txt
ollama pull mistral
```

Copy `.env.example` to `.env` and adjust the settings if needed:

```dotenv
OLLAMA_MODEL=mistral
SLACK_WEBHOOK_URL=
```

PowerShell copy command:

```powershell
Copy-Item .env.example .env
```

The Slack webhook is optional. To use it, set `SLACK_WEBHOOK_URL` in `.env` to your Slack incoming-webhook URL. Keep `.env` private; it is excluded from Git.

## Run an analysis

Analyze up to five recent headlines once:

```bash
python main.py
```

Choose a headline limit or run repeatedly:

```bash
python main.py --limit 10
python main.py --every 15
python main.py --limit 10 --every 15
```

`--every` is the repeat interval in minutes. The process continues until stopped. During a repeated run, headlines already analyzed in that process are skipped.

Each successful run prints formatted signals and saves a file like `outputs/market_analysis_YYYYMMDD_HHMMSS.json`. Each file contains an `analyses` array with the headline, link, direction, confidence, key catalysts, matched tickers, and any calculated trade levels.

## Optional dashboard and backtesting

Install the dashboard and analysis dependencies:

```bash
python -m pip install -r requirements-extra.txt
```

Start the Streamlit dashboard:

```bash
streamlit run dashboard.py
```

The dashboard lets you view saved analysis runs and backtest available non-neutral signals against subsequent closing prices. You can also run the backtest from the terminal:

```bash
python -m analyzer.backtest
```

Backtesting requires saved JSON analyses and internet access to retrieve historical prices. Results depend on the available data and should not be treated as evidence of future performance.

## Optional headline-model comparison

`compare.py` compares Ollama/Mistral with FinBERT on a labeled CSV. Install `requirements-extra.txt` first. The CSV must have **no header** and two columns in this order: `label,headline`. Labels should be `positive`, `negative`, or `neutral`.

```bash
python compare.py path/to/labeled_headlines.csv --n 100
```

The script writes predictions to `comparison.csv`. FinBERT model files may be downloaded the first time it runs.

## Tests

Run the test suite with:

```bash
python -m pytest
```

## Project layout

```text
analyzer/       News retrieval, model analysis, prices, output, and backtesting
tests/          Pipeline and backtest tests
outputs/        Generated timestamped analysis JSON files (not tracked by Git)
main.py         Command-line analysis runner
dashboard.py    Streamlit dashboard
compare.py      Optional Mistral and FinBERT comparison
```

## Data and limitations

- News currently comes from the CNBC RSS feed configured in `analyzer/news.py`.
- Ticker selection uses a small keyword-to-symbol mapping in `analyzer/agent.py`; it is not comprehensive.
- Prices are fetched from Yahoo Finance and may be delayed, missing, or subject to service changes.
- The model runs locally, but headline content and price data are requested over the internet. Configuring Slack sends alert text to Slack.
- Trade levels are fixed illustrative percentages, not price forecasts or recommendations.
