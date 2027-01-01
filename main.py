import argparse
import os
import time

from dotenv import load_dotenv

from analyzer.agent import MarketAnalysisAgent
from analyzer.output import format_alert, save_analysis, send_slack


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Local-LLM market news analyzer")
    parser.add_argument("--limit", type=int, default=5, help="headlines per run")
    parser.add_argument("--every", type=int, default=0, help="repeat every N minutes")
    args = parser.parse_args()

    agent = MarketAnalysisAgent(os.getenv("OLLAMA_MODEL", "mistral"))
    seen = set()
    while True:
        analyses = [a for a in agent.analyze_market_news(args.limit) if a["title"] not in seen]
        seen.update(a["title"] for a in analyses)
        if analyses:
            print("\n\n".join(format_alert(a) for a in analyses))
            print(f"\nSaved to {save_analysis(analyses)}")
            if webhook := os.getenv("SLACK_WEBHOOK_URL"):
                send_slack(analyses, webhook)
        else:
            print("No new analyses.")
        if not args.every:
            break
        time.sleep(args.every * 60)


if __name__ == "__main__":
    main()
