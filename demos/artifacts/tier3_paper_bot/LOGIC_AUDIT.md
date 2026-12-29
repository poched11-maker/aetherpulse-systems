# Logic audit

- `paper_mode` must be true; construction in live mode raises a safety rejection.
- Orders require unique client IDs, positive prices, valid sides, and quantity within the configured cap.
- Buy stops must be below the reference price; sell stops must be above it.
- The configured open-position count is checked before an order reaches the mock broker.
- Reaching the daily realized-loss limit blocks further orders.
- The only broker implementation in this sample is an in-memory mock with no network code.
