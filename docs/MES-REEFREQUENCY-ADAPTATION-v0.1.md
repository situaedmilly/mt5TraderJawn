# MES REEFREQUENCY — Instrument Adaptation Contract v0.1

**Status:** research-only candidate. Not a validated strategy, trade signal, or execution system.

## Constitutional separation

- SPYGLITCH REEFREQUENCY remains the original SPY/options research doctrine.
- This package is a separate MES instrument-specific translation and measurement layer.
- Cross-market translation does not establish predictive power or causal leadership.
- No live feed, broker connection, order routing, prop-firm integration, or execution authority is implemented here.
- Missing observations remain missing. No synthetic prices, inferred liquidity, or fabricated options data.

## Doctrine layers preserved

- The SPYGLITCH observation layer remains direction-neutral: observe structure and liquidity mutation without assuming that a wall is support or resistance.
- The separately recorded weekly REEFREQUENCY operating overlay is bearish until disproven, prefers rejection after a relief rally over chasing an extended red candle, and requires reclaim + hold + higher low before classifying a bullish reversal. No trade is the result when directional confirmation is absent.
- The directional overlay must remain a separately versioned research dimension. It must not be silently merged into the neutral event vocabulary or treated as a permanent market bias.
- A November 5, 2026 SPY execution map is a dated, single-session historical example, not a reusable threshold set, recurring event definition, or MES calibration. Its prices must not be promoted into protocol defaults.

## Instrument contract

CME Micro E-mini S&P 500 futures (MES):
- Contract multiplier: USD 5 × S&P 500 index.
- Minimum outright tick: 0.25 index points.
- Tick value: USD 1.25 per contract.
- Point value: USD 5 per contract.

Source: CME Group, https://www.cmegroup.com/markets/equities/sp/micro-e-mini-sand-p-500/specs.html

## Translation method

A SPY price level is mapped to MES using a contemporaneous paired observation:

- scale = observed MES price / observed SPY price
- mapped MES level = observed MES price + (SPY level - observed SPY price) × scale

The ratio is a local observed scale factor, not a permanent 10:1 constant. Both source timestamps are mandatory and must pass an explicit skew tolerance before a paired translation is accepted. The historical approximately $2 SPY displacement can be supplied as a research input and translated using the local ratio; it is not hardcoded as a MES target or prediction. SPY ETF price and MES futures price are distinct instruments; futures basis, dividends, financing, session differences, and timestamp skew can change the relationship. Mapped levels are snapped to the MES 0.25-point outright tick, while the unrounded value is retained for audit.

## Adaptation vocabulary

| SPY research construct | MES observable analogue | Evidence required |
|---|---|---|
| Strike chamber | Price zone / measured liquidity region | Explicit source and timestamp |
| Options wall | Observable order-book liquidity | Depth feed; never inferred from price alone |
| Strike migration | Price/volume/liquidity migration | Paired time-series observations |
| Liquidity void | Thin-book / low-depth displacement | Depth data and defined sampling |
| Chamber escape | Break, then acceptance/rejection | Bar/tick data and predeclared rule |
| REEFREQUENCY | Temporal recurrence | Repeated events, fixed event definition |
| Displacement lab | MES point/tick displacement | Contract-specific tick and dollar accounting |

## Research sequence

1. Observe SPY and MES independently.
2. Pair only observations within timestamp tolerance.
3. Locate SPY research levels and MES-native price/liquidity structures separately.
4. Translate SPY levels using the paired local ratio.
5. Measure MES reaction, displacement, acceptance, and recurrence.
6. Preserve all observations and contradictions; do not convert them into an order.

## Explicitly not implemented

- Original strategy exact signal thresholds and complete feature definitions.
- An assumed $2 SPY-to-20-point MES conversion.
- Order-book analytics without depth data.
- Statistical edge claims, backtest results, or profitability claims.
- Position sizing recommendations or prop-firm rule adapters.
- Brokerage connectivity, order proposals, or execution.

## Validation gates before any strategy claim

- Paired, timestamped SPY/MES dataset with source and contract month.
- Session-aware sampling and explicit handling of futures rollover.
- Separate regular/extended-hours treatment.
- Out-of-sample evaluation with transaction costs, slippage, commissions, and realistic fills.
- Predeclared event definitions and recurrence windows to prevent hindsight selection.
- Risk-of-ruin and drawdown analysis at intended contract count.

## Authority boundary

This module is observation and measurement only. A mapped level is not a signal. A signal is not an order. No broker call or order transport exists in this module.
