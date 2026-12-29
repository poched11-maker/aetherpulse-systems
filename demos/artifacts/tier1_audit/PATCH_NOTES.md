# Recommended patch notes

1. Remove every reference to `close[t + 1]` from signal generation.
2. Store a signal timestamp and make execution occur on the next bar, not the bar whose closing price created the signal.
3. Apply fees on both sides and a conservative spread/slippage model to each fill.
4. Reject orders above an explicit maximum size and halt when the daily loss cap is reached.
5. Add deterministic replay, future-truncation, cost-drag, and session-concentration tests.

These notes describe changes to the fictional sample only. They are not a patch to a live or client system.
