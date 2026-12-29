# Strategy & Entry Audit — Synthetic Example

## Scope and assumptions

This dry run reviews an intentionally flawed, fictional close-based strategy and an aggregate-only three-session summary. No real trading history or client source code was used. The findings below are limited to the behavior shown in this example.

## Synthetic source excerpt under review

```python
def should_enter(bars, t):
    return bars[t + 1].close > bars[t].close

def assumed_fill(bars, t):
    return bars[t].close
```

This short excerpt is deliberately flawed. It is included so the demo's findings point to reviewable evidence rather than claiming an audit of unavailable client code.

## Findings

### 1. Critical — the signal reads a future bar

The example defines a signal using `close[t + 1] > close[t]`. At decision time `t`, the next bar's close does not exist yet. This is look-ahead bias and can make historical entries appear earlier or better than they could have been.

**Correction:** compute the signal from bars through `t` only. Add a future-truncation test: appending or changing later bars must not change already completed earlier trades.

### 2. High — the signal and fill use the same completed close

The example evaluates a condition using the final close of bar `t` and then assumes a fill at that same close. The close is only known once the bar has completed, so a strategy cannot generally observe it and also guarantee a fill at that exact price.

**Correction:** record the signal at bar close and simulate execution at the next bar's open, with a stated order type and slippage assumption. If a different execution model is intended, document what information is available at the decision timestamp.

### 3. High — fees, spread, and slippage are omitted

The example reports gross price movement as profit. It does not subtract commissions or model the bid/ask spread and adverse execution. A gross-positive trade can be net-negative after those costs.

**Correction:** publish the cost assumptions separately and calculate net P&L after entry and exit friction. Re-run a cost sensitivity rather than presenting a single friction-free result.

### 4. High — no hard position or loss limits are defined

The example has no maximum quantity, open-position cap, per-trade stop, or daily loss halt. A signal rule alone does not bound exposure.

**Correction:** require explicit limits before implementation; validate each order before routing; and test each rejection path independently.

### 5. Medium — session concentration is not measured

The fictional summary combines three synthetic sessions and does not provide trades or P&L by session. The concentration cannot be calculated from the supplied summary. A pooled metric could hide whether results depend on a single narrow market regime.

**Correction:** include trade count and net results by session, show the largest-session share, and label thin or concentrated samples. Do not generalize an aggregate-only summary to other sessions or market conditions.

## Audit conclusion

The described backtest is not decision-grade because its signal uses unavailable future information and its fills ignore execution timing and costs. Session concentration is unmeasured because the example summary omits per-session data. The example should be corrected and re-tested before interpreting any performance output. This audit does not assess profitability or suitability.
