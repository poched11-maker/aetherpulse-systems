# Tier 2 — causal backtest dry run

This sample is a standalone standard-library Python backtester. It uses five synthetic sessions of 5-minute OHLCV bars and a simple breakout example. It is not intended to demonstrate a profitable strategy.

Recreate the fixture and run the report:

```powershell
python backtest.py --generate-sample
python backtest.py
python -m unittest discover -s tests -v
```

Execution assumptions: a signal is created at bar close, the entry occurs at the next bar open, the stop takes priority if stop and target both touch in the same bar, and commission/slippage are charged on both sides. The code makes no network calls.
