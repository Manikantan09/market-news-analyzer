# Market News Analyzer

RSS headlines -> local LLM (Ollama) -> structured signal -> real prices -> JSON + Slack.

## Run
1. Install [Ollama](https://ollama.com), then `ollama pull mistral`
2. `python -m venv .venv` and activate it
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` (Slack webhook is optional)
5. `python main.py` (or `python main.py --every 15`)

Tests: `python -m pytest`

## Limits
- Experimental, not financial advice. Signals are not backtested.
- Target (5%) and stop (3%) are fixed rules, not predictions.
- Prices are the latest daily bar from Yahoo Finance and may be delayed.
- The model runs locally; news and prices come from the internet, and Slack alerts leave your machine.
