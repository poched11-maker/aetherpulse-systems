import unittest
from dataclasses import replace
from pathlib import Path

from backtest import Bar, Config, load_bars, run_backtest, summarize


ROOT = Path(__file__).resolve().parents[1]


class BacktestDryRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bars = load_bars(ROOT / "sample_candles.csv")

    def test_fixture_is_synthetic_multisession_and_has_substantial_sample(self):
        self.assertGreaterEqual(len(self.bars), 100)
        self.assertGreaterEqual(len({bar.timestamp_utc[:10] for bar in self.bars}), 5)
        self.assertEqual({bar.symbol for bar in self.bars}, {"SYNTH/USDT"})

    def test_signal_fills_next_open_and_costs_are_charged(self):
        bars = [Bar(f"2026-01-01T00:{i:02d}:00Z", 100+i, 100+i, 100+i, 100+i, 10, "SYNTH") for i in range(5)]
        signal = lambda rows, index: index == 1
        trades = run_backtest(bars, Config(stop_pct=0.5, target_pct=0.5, max_hold_bars=1), signal)
        self.assertEqual(len(trades), 1)
        expected_entry = bars[2].open * (1 + Config().slippage_rate)
        self.assertAlmostEqual(trades[0].entry_price, expected_entry)
        self.assertGreater(trades[0].fees, 0)

    def test_costs_reduce_net_pnl_for_identical_signals(self):
        signal = lambda rows, index: index == 1
        free = run_backtest(self.bars[:24], replace(Config(), commission_rate=0, slippage_rate=0), signal)
        charged = run_backtest(self.bars[:24], Config(), signal)
        self.assertEqual(len(free), len(charged))
        self.assertLess(charged[0].net_pnl, free[0].net_pnl)

    def test_summary_reports_drawdown_and_session_concentration_fields(self):
        trades = run_backtest(self.bars)
        report = summarize(self.bars, trades, Config())
        self.assertEqual(report["bars"], len(self.bars))
        self.assertIn("max_drawdown_dollars", report)
        self.assertIn("largest_session_trade_share_pct", report)
        self.assertIn("per_session", report)


if __name__ == "__main__":
    unittest.main()
