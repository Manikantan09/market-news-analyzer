import json

from analyzer.agent import MarketAnalysisAgent, Signal
from analyzer.output import format_alert, save_analysis
from analyzer.prices import trade_plan


class FakeChain:
    def invoke(self, _):
        return Signal(market_direction="BULLISH", key_catalysts=["earnings"], confidence="LOW")


def test_trade_levels():
    assert trade_plan("BULLISH", 100)["target"] == 105
    assert trade_plan("BEARISH", 100)["stop"] == 103
    assert trade_plan("NEUTRAL", 100) == {"action": "HOLD"}


def test_pipeline(tmp_path):
    agent = MarketAnalysisAgent(chain=FakeChain(), price_fn={"SPY": 100.0}.get)
    result = agent.analyze_news({"title": "Stock market rallies", "snippet": "s"})
    assert [t["ticker"] for t in result["trades"]] == ["SPY"]
    assert "SPY: BUY" in format_alert(result)
    assert json.loads(save_analysis([result], tmp_path).read_text())["analyses"]