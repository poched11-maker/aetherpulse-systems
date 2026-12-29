import unittest
from pathlib import Path

from backtest import Bar, Config, load_bars, run_backtest


ROOT = Path(__file__).resolve().parents[1]


class CausalIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bars = load_bars(ROOT / "sample_candles.csv")

    def test_future_changes_do_not_rewrite_completed_past_trades(self):
        cutoff = 143
        full = run_backtest(self.bars)
        altered = list(self.bars[:cutoff + 1])
        for index, bar in enumerate(self.bars[cutoff + 1:], start=cutoff + 1):
            price = 900 + index
            altered.append(Bar(bar.timestamp_utc, price, price + 1, price - 1, price, bar.volume, bar.symbol))
        changed = run_backtest(altered)
        completed_full = [trade for trade in full if trade.exit_timestamp_utc <= self.bars[cutoff].timestamp_utc]
        completed_changed = [trade for trade in changed if trade.exit_timestamp_utc <= self.bars[cutoff].timestamp_utc]
        self.assertEqual(completed_full, completed_changed)

    def test_replay_is_deterministic(self):
        self.assertEqual(run_backtest(self.bars, Config()), run_backtest(self.bars, Config()))


if __name__ == "__main__":
    unittest.main()
