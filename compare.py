"""Compare Mistral and FinBERT on labelled headlines."""
import argparse

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from transformers import pipeline

from analyzer.agent import MarketAnalysisAgent

MAP = {"BULLISH": "positive", "BEARISH": "negative", "NEUTRAL": "neutral"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", help="no header; columns: label, headline")
    p.add_argument("--n", type=int, default=100)
    args = p.parse_args()

    data = pd.read_csv(args.csv, names=["label", "headline"], encoding="latin-1")
    data = data.sample(min(args.n, len(data)), random_state=42)

    finbert = pipeline("text-classification", model="ProsusAI/finbert")
    chain = MarketAnalysisAgent().chain
    preds = {"FinBERT": [r["label"] for r in finbert(data.headline.tolist(), truncation=True)],
             "Mistral": []}
    for i, text in enumerate(data.headline, 1):
        try:
            signal = chain.invoke({"title": text, "snippet": ""})
            preds["Mistral"].append(MAP[signal.market_direction])
        except Exception:
            preds["Mistral"].append("failed")  # counts as wrong
        print(f"Mistral {i}/{len(data)}", end="\r")

    print()
    labels = ["positive", "negative", "neutral"]
    for name, pred in preds.items():
        print(f"{name}: accuracy {accuracy_score(data.label, pred):.3f}, macro F1 "
              f"{f1_score(data.label, pred, labels=labels, average='macro', zero_division=0):.3f}")
    data.assign(**preds).to_csv("comparison.csv", index=False)


if __name__ == "__main__":
    main()
