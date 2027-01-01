"""JSON history and Slack alerts."""
import json
import time
from pathlib import Path

import requests


def save_analysis(analyses: list, output_dir: str = "outputs") -> Path:
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"market_analysis_{time.strftime('%Y%m%d_%H%M%S')}.json"
    path.write_text(json.dumps({"analyses": analyses}, indent=2), encoding="utf-8")
    return path


def format_alert(a: dict) -> str:
    lines = [f"*{a['market_direction']}* ({a['confidence']}) - {a['title']}"]
    for t in a["trades"]:
        levels = "" if t["action"] == "HOLD" else \
            f" entry {t['entry']}, target {t['target']}, stop {t['stop']}"
        lines.append(f"• {t['ticker']}: {t['action']}{levels}")
    return "\n".join(lines + ["_Experimental output, not financial advice._"])


def send_slack(analyses: list, webhook: str) -> None:
    for a in analyses:
        try:
            requests.post(webhook, json={"text": format_alert(a)}, timeout=10).raise_for_status()
        except requests.RequestException as exc:
            print(f"Slack failed: {type(exc).__name__}")  # don't log the secret URL
