# Tier 1 — audit dry run

This folder is a reviewable example of a $250 strategy audit. It identifies timing, look-ahead, friction, risk-control, and sample-concentration issues in a fictional scenario.

Run the checks from this folder:

```powershell
python -m unittest discover -s tests -v
```

All facts in the example are synthetic. There is no broker integration, market feed, or profitability claim.
