# Logic audit

- Decision inputs must stop at the completed bar used to create the signal.
- Orders created at bar close are modeled at the next available bar open.
- Net results include documented commission and slippage assumptions.
- Quantity, per-trade risk, open-position count, and daily loss limits must be explicit.
- Results are split by session so concentration is visible.
- This synthetic example contains no real broker call and no financial advice.
