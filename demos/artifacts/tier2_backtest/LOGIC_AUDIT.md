# Logic audit

- Breakout input uses the completed current close and only highs from the preceding 12 bars.
- A signal observed at bar close is filled at the next bar open.
- When stop and target both touch inside one OHLC bar, the stop is applied first.
- Entry and exit include commission and adverse slippage assumptions.
- Stop, target, and maximum holding period are deterministic and configurable.
- The fixture is generated with a fixed seed and labeled synthetic; it is not historical market data.
