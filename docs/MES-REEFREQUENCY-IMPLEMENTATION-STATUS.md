# MES REEFREQUENCY — Implementation Status

**Candidate:** v0.1 research implementation  
**Branch:** `mes-reefreq/research-v0.1`  
**Scope:** MES contract constants, SPY/MES translation, timestamp synchronization, cash-index basis, structural event assessment, first-passage outcome ledger, tick alignment, and deterministic tests.

## Implemented

- CME MES contract constants: $5/point, 0.25-point tick, $1.25/tick.
- Timezone-aware paired SPY/MES observation contract with source labels and explicit MES contract month.
- Local paired-price-ratio translation; no fixed 10:1 assumption; unrounded and tick-aligned results retained.
- Independent SPY/MES timestamp-skew gate with explicit tolerance and fail-closed result.
- Cash-index/MES basis measurement requiring source provenance, contract month, matching session IDs, and bounded timestamp skew.
- Evidence-only structural event model: TOUCH, BREAK, ACCEPTANCE, WALL_WEAKENING, CORRIDOR_OPEN, DISPLACEMENT, plus REJECTION, RECLAIM, RESET vocabulary.
- Sequence assessment detects incomplete, out-of-order, and contradictory-direction observations; it does not emit a trade signal.
- First-passage outcome ledger measures target-first, adverse-first, or unresolved outcomes from ordered price samples using explicitly supplied thresholds. Captures MFE, MAE, actual samples examined, and passage evidence ID. OHLC intrabar order is not inferred.
- Provenance metadata and explicit `execution_authority: false`.

## Doctrine preserved

SPYGLITCH REEFREQUENCY remains the original SPY/options research doctrine. Its general loop remains OBSERVE → LOCATE → WAIT FOR MUTATION → WITNESS DISPLACEMENT → CAPTURE EVIDENCE → RESET. A wall is a concentration, not automatic support/resistance. TOUCH, BREAK, and ACCEPTANCE remain distinct states. The new MES module maps these into MES-observable evidence without importing SPY options assumptions or directional bias. Historical ~$2 SPY displacement remains a research hypothesis, not a hardcoded MES target; target and adverse distances must be explicitly declared by each research protocol.

## Not implemented / not proven

- No actual paired market observations ingested; no data vendor or brokerage feed connected.
- No SPY options chain or depth feed connected.
- No session calendar or active-contract selector; contract month and session IDs are supplied explicitly by a future adapter.
- Basis measurement exists, but no roll/basis history, carry model, or roll-adjustment policy has been validated.
- No recurrence statistics, validated MES signal rules, backtest, or expectancy results.
- No order proposal, execution, or prop-firm adapter.
- Tests are authored but have not been executed in a checked-out repository environment.

## Next engineering gates

1. Connect a licensed historical/intraday source for SPY, cash S&P index, and active MES contract.
2. Implement source-specific session calendar and explicit contract-roll handling.
3. Recontact exact original SPYGLITCH event thresholds and recurrence windows before implementing a detector; do not invent them.
4. Execute deterministic tests locally, then out-of-sample research including commissions, fees, slippage, and realistic fills.
