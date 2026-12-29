"""Causal, cost-aware synthetic OHLCV example for the Tier 2 demo."""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median
from typing import Callable, Iterable


ROOT = Path(__file__).resolve().parent
LOOKBACK_BARS = 12


@dataclass(frozen=True)
class Bar:
    timestamp_utc: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    symbol: str


@dataclass(frozen=True)
class Config:
    quantity: float = 1.0
    commission_rate: float = 0.001
    slippage_rate: float = 0.0005
    stop_pct: float = 0.006
    target_pct: float = 0.009
    max_hold_bars: int = 8
    initial_capital: float = 10_000.0


@dataclass(frozen=True)
class Trade:
    entry_timestamp_utc: str
    exit_timestamp_utc: str
    entry_price: float
    exit_price: float
    quantity: float
    gross_pnl: float
    fees: float
    slippage_cost: float
    net_pnl: float
    exit_reason: str


EntrySignal = Callable[[list[Bar], int], bool]


def load_bars(path: str | Path) -> list[Bar]:
    bars: list[Bar] = []
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            bars.append(Bar(
                row["timestamp_utc"], float(row["open"]), float(row["high"]),
                float(row["low"]), float(row["close"]), float(row["volume"]), row["symbol"],
            ))
    if len(bars) < 100:
        raise ValueError("sample must contain at least 100 bars")
    if [bar.timestamp_utc for bar in bars] != sorted({bar.timestamp_utc for bar in bars}):
        raise ValueError("timestamps must be unique and ascending")
    for bar in bars:
        if not bar.symbol or bar.volume < 0 or bar.low > min(bar.open, bar.close) or bar.high < max(bar.open, bar.close):
            raise ValueError(f"invalid OHLCV row at {bar.timestamp_utc}")
    return bars


def breakout_signal(bars: list[Bar], index: int, lookback: int = LOOKBACK_BARS) -> bool:
    """Use the completed current close versus highs strictly before this bar."""
    if index < lookback:
        return False
    prior = bars[index - lookback:index]
    prior_high = max(item.high for item in prior)
    typical_volume = median(item.volume for item in prior)
    return bars[index].close > prior_high and bars[index].volume >= typical_volume


def run_backtest(bars: Iterable[Bar], config: Config = Config(), signal: EntrySignal = breakout_signal) -> list[Trade]:
    rows = list(bars)
    if config.quantity <= 0 or config.max_hold_bars <= 0 or config.initial_capital <= 0:
        raise ValueError("quantity, hold bars, and capital must be positive")
    if min(config.commission_rate, config.slippage_rate, config.stop_pct, config.target_pct) < 0:
        raise ValueError("cost and exit rates must be non-negative")
    trades: list[Trade] = []
    position: dict[str, float | int | str] | None = None
    pending = False

    for index, bar in enumerate(rows):
        if pending:
            raw_entry = bar.open
            entry_fill = raw_entry * (1 + config.slippage_rate)
            position = {"entry_index": index, "entry_raw": raw_entry, "entry_fill": entry_fill,
                        "entry_ts": bar.timestamp_utc, "entry_fee": entry_fill * config.quantity * config.commission_rate}
            pending = False

        if position is not None:
            entry_fill = float(position["entry_fill"])
            stop = entry_fill * (1 - config.stop_pct)
            target = entry_fill * (1 + config.target_pct)
            held = index - int(position["entry_index"])
            raw_exit: float | None = None
            reason = ""
            # If both barriers touch in one OHLC bar, assume the adverse stop first.
            if bar.low <= stop:
                raw_exit, reason = stop, "stop"
            elif bar.high >= target:
                raw_exit, reason = target, "target"
            elif held >= config.max_hold_bars:
                raw_exit, reason = bar.close, "time"
            if raw_exit is not None:
                exit_fill = raw_exit * (1 - config.slippage_rate)
                exit_fee = exit_fill * config.quantity * config.commission_rate
                fees = float(position["entry_fee"]) + exit_fee
                slippage = ((float(position["entry_fill"]) - float(position["entry_raw"])) + (raw_exit - exit_fill)) * config.quantity
                gross = (raw_exit - float(position["entry_raw"])) * config.quantity
                net = (exit_fill - entry_fill) * config.quantity - fees
                trades.append(Trade(str(position["entry_ts"]), bar.timestamp_utc, entry_fill, exit_fill,
                                    config.quantity, gross, fees, slippage, net, reason))
                position = None

        if position is None and not pending and index < len(rows) - 1 and signal(rows, index):
            # Signal is known at this close; execution is scheduled for next bar open.
            pending = True
    return trades


def summarize(bars: list[Bar], trades: list[Trade], config: Config) -> dict[str, object]:
    equity = config.initial_capital
    peak = equity
    max_drawdown = 0.0
    by_session: dict[str, dict[str, float | int]] = {}
    for trade in trades:
        equity += trade.net_pnl
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, peak - equity)
        day = trade.entry_timestamp_utc[:10]
        session = by_session.setdefault(day, {"trade_count": 0, "net_pnl": 0.0})
        session["trade_count"] = int(session["trade_count"]) + 1
        session["net_pnl"] = float(session["net_pnl"]) + trade.net_pnl
    winners = sum(trade.net_pnl > 0 for trade in trades)
    session_trade_counts = [int(item["trade_count"]) for item in by_session.values()]
    return {
        "data_label": "synthetic, deterministic 5-minute OHLCV; not market history",
        "symbol_label": bars[0].symbol if bars else "SYNTH",
        "bars": len(bars),
        "sessions": len({bar.timestamp_utc[:10] for bar in bars}),
        "trade_count": len(trades),
        "gross_pnl": round(sum(item.gross_pnl for item in trades), 4),
        "fees": round(sum(item.fees for item in trades), 4),
        "slippage_cost": round(sum(item.slippage_cost for item in trades), 4),
        "net_pnl": round(sum(item.net_pnl for item in trades), 4),
        "return_pct_on_synthetic_capital": round(sum(item.net_pnl for item in trades) / config.initial_capital * 100, 4),
        "win_rate_pct": round(winners / len(trades) * 100, 2) if trades else 0.0,
        "max_drawdown_dollars": round(max_drawdown, 4),
        "largest_session_trade_share_pct": round(max(session_trade_counts, default=0) / len(trades) * 100, 2) if trades else 0.0,
        "per_session": by_session,
        "fill_model": "signal at bar close; next-bar open entry; adverse stop wins if both barriers touch",
        "cost_assumptions": {"commission_each_side_pct": config.commission_rate * 100, "slippage_each_side_pct": config.slippage_rate * 100},
    }


def generate_synthetic_bars() -> list[Bar]:
    rng = random.Random(7312026)
    bars: list[Bar] = []
    start = datetime(2026, 6, 1, tzinfo=timezone.utc)
    previous_close = 100.0
    directions = (1, -1, 1, -1, 1)
    for day, direction in enumerate(directions):
        start_day = start + timedelta(days=day)
        for index in range(48):
            burst = direction * 0.20 if 10 <= index < 18 else (-direction * 0.14 if 31 <= index < 37 else 0.0)
            cycle = 0.11 * math.sin(index * 0.41)
            change = burst + cycle + rng.gauss(0, 0.11)
            open_price = previous_close
            close = max(1.0, open_price + change)
            wick = abs(rng.gauss(0.055, 0.025))
            high = max(open_price, close) + wick
            low = max(0.1, min(open_price, close) - wick)
            timestamp = start_day + timedelta(minutes=5 * index)
            bars.append(Bar(timestamp.isoformat().replace("+00:00", "Z"), open_price, high, low, close,
                            float(rng.randint(500, 4500)), "SYNTH/USDT"))
            previous_close = close
    return bars


def write_synthetic_sample(path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=Bar.__dataclass_fields__)
        writer.writeheader()
        writer.writerows(asdict(item) for item in generate_synthetic_bars())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "sample_candles.csv")
    parser.add_argument("--generate-sample", action="store_true")
    args = parser.parse_args()
    if args.generate_sample:
        write_synthetic_sample(args.data)
    bars = load_bars(args.data)
    config = Config()
    trades = run_backtest(bars, config)
    print(json.dumps(summarize(bars, trades, config), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
