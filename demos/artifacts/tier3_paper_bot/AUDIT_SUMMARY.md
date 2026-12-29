# Tier 3 paper execution dry run

**Scenario:** one valid synthetic order is passed to an in-memory mock broker. Four unsafe follow-up cases are rejected: duplicate order ID, position above the quantity cap, stop on the wrong side of the reference price, and an order after the daily loss cap is reached.

**Result:** exactly one paper order is accepted; no network client or broker account is created or contacted. Live mode is refused by the sample configuration.

This is an offline safety demonstration, not a production trading bot or a performance claim.
