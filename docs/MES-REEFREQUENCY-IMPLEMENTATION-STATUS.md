# MES REEFREQUENCY — Implementation Status

**Candidate:** v0.1  
**Branch:** `mes-reefreq/research-v0.1`  
**Scope:** contract constants, paired local-ratio translation, source timestamp synchronization gate, structural event assessment, tick alignment, gross contract-value arithmetic, and deterministic unit tests.

## Implemented in this candidate

- CME MES contract constants: $5/point, 0.25-point tick, $1.25/tick.
- Timezone-aware paired SPY/MES observation contract with required source labels and explicit MES contract month.
- Local paired-price-ratio translation; no fixed 10:1 assumption.
- MES tick-aligned translated level while preserving unrounded values.
- Gross point/tick value helpers, excluding costs.
- Independent SPY/MES timestamp-skew gate with explicit tolerance and fail-closed result.
- Evidence-only structural event model: TOUCH, BREAK, ACCEPTANCE, WALL_WEAKENING, CORRIDOR_OPEN, DISPLACEMENT, plus REJECTION, RECLAIM, RESET vocabulary.
- Sequence assessment detects incomplete, out-of-order, and contradictory-direction observations. It does not emit a trade signal.
- Provenance metadata and explicit `execution_authority: false`.

## Doctrine preserved

SPYGLITCH REEFREQUENCY remains the original SPY/options research doctrine. Its general loop remains OBSERVE → LOCATE → WAIT FOR MUTATION → WITNESS DISPLACEMENT → CAPTURE EVIDENCE → RESET. A wall is a concentration, not automatic support/resistance. TOUCH, BREAK, and ACCEPTANCE remain distinct states. The new MES module maps these into MES-observable evidence without importing SPY options assumptions or directional bias.

## Not implemented / not proven

- No actual paired market observations ingested; no data vendor or brokerage feed connected.
- No SPY options chain or depth feed connected.
- No session calendar, active-contract selector, roll/basis adjustment, or stale-feed rejection beyond paired timestamp skew.
- No recurrence statistics, MES signal rules, backtest, or expectancy results.
- No order proposal, execution, or prop-firm adapter.

## Next required evidence

1. Capture synchronized SPY, S&P index reference, and active MES contract observations with source and contract month.
2. Add session, expiry/roll, and basis controls.
3. Define recurrence windows and event thresholds only from source doctrine and measured data; no invented constants.
4. Run deterministic tests in the repository environment, then out-of-sample research with costs and slippage.
