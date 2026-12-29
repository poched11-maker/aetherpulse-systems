# Tier 2 causal backtest dry run

The seeded fixture contains 240 synthetic 5-minute bars across five sessions. The deterministic run produced 9 trades: gross P&L **$1.9882**, fees **$1.8205**, modeled slippage **$0.9103**, net P&L **-$0.7426**, win rate **44.44%**, maximum drawdown **$1.4023**, and largest-session trade share **33.33%**. The one-unit example's costs exceed its gross P&L.

Assumptions are 0.10% commission and 0.05% slippage per side, a 0.60% stop, a 0.90% target, and an eight-bar time exit. If stop and target both touch in one OHLC bar, the stop is assumed first. These values describe a synthetic, deterministic fixture only; they are not market history or a claim about expected trading results. Recreate them with `python backtest.py --generate-sample` followed by `python backtest.py`.
