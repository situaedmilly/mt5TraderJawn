# MES REEFREQUENCY — Implementation Status

**Candidate:** v0.1  
**Branch:** `mes-reefreq/research-v0.1`  
**Scope:** instrument constants, paired local-ratio translation, tick alignment, gross contract-value arithmetic, and deterministic unit tests.

## Implemented in this candidate

- CME MES contract constants: $5/point, 0.25-point tick, $1.25/tick.
- Timezone-aware paired SPY/MES observation contract.
- Required source labels and explicit MES contract month.
- Local paired ratio translation; no fixed 10:1 assumption.
- MES tick-aligned translated level while preserving unrounded result.
- Gross point/tick value helpers; excludes commissions, fees, slippage and financing.
- Provenance metadata and explicit `execution_authority: false`.

## Not implemented / not proven

- No actual paired market observations were ingested.
- No data vendor or brokerage feed is connected.
- No independent source timestamps or skew gate are implemented yet.
- No SPYGLITCH options analytics are imported or duplicated.
- No MES signal rules, recurrence detector, backtest, or expectancy results.
- No order, proposal, execution, or prop-firm adapter.

## Next required evidence

1. Approve a paired data source and capture format.
2. Collect synchronized SPY, S&P index reference, and active MES contract observations.
3. Add session, expiry/roll, and basis controls.
4. Define exact event semantics from the original SPYGLITCH doctrine before coding a recurrence detector.
5. Run deterministic fixture tests, then out-of-sample research with costs and slippage.
