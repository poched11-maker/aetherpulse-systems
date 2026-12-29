"""Run an offline paper-mode safety scenario against MockBroker."""

from __future__ import annotations

import json

from bot import BotConfig, PaperExecutionBot, RiskRejected, sample_intent


def main() -> int:
    bot = PaperExecutionBot(BotConfig(paper_mode=True, max_quantity=0.5, max_open_positions=2, daily_loss_limit=100))
    events: list[dict[str, str]] = []
    accepted = bot.submit(sample_intent())
    events.append({"case": "valid paper order", "result": str(accepted["status"])})

    for case, action in (
        ("duplicate order id", lambda: bot.submit(sample_intent())),
        ("position above size cap", lambda: bot.submit(sample_intent("demo-002", quantity=0.75))),
        ("stop on wrong side", lambda: bot.submit(type(sample_intent())("demo-003", "SYNTH/USDT", "buy", 0.25, 100.0, 101.0))),
    ):
        try:
            action()
            result = "unexpectedly accepted"
        except RiskRejected as error:
            result = f"rejected: {error}"
        events.append({"case": case, "result": result})

    bot.record_realized_pnl(-100.0)
    try:
        bot.submit(sample_intent("demo-004"))
        result = "unexpectedly accepted"
    except RiskRejected as error:
        result = f"rejected: {error}"
    events.append({"case": "daily loss kill switch", "result": result})

    report = {
        "mode": "paper/simulation only",
        "broker": "in-memory MockBroker; no network adapter",
        "mock_orders_sent": len(bot.broker.orders),
        "accepted_orders": 1,
        "rejected_safety_cases": 4,
        "events": events,
    }
    print(json.dumps(report, indent=2))
    return 0 if len(bot.broker.orders) == 1 and all("rejected:" in item["result"] for item in events[1:]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
