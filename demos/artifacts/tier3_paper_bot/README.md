# Tier 3 — paper execution wrapper dry run

This example demonstrates order validation and risk rejection with an in-memory mock broker. It contains no real broker adapter, API credentials, network calls, or live-trading switch.

Run the paper scenario and its tests:

```powershell
python dry_run.py
python -m unittest discover -s tests -v
```

The sample intentionally stays paper-only. A client execution build would require a separately scoped broker integration, client-owned credentials, and review of the client's exact risk limits.
