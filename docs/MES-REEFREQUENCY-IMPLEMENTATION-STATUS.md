# MES REEFREQUENCY — Implementation Status

**Candidate:** v0.1 research implementation
**Branch:** `mes-reefreq/research-v0.1`
**Scope:** MES contract constants, SPY/MES translation, timestamp synchronization, cash-index basis, structural event assessment, first-passage outcome ledger, tick alignment, provider preflight, raw event journaling, and immutable research-protocol registration.

## Implemented

- CME MES contract constants: $5/point, 0.25-point tick, $1.25/tick.
- Timezone-aware paired SPY/MES observation contract with independent source timestamps, explicit skew tolerance, source labels, and MES contract month; translation rejects unsynchronized pairs.
- Local paired-price-ratio translation; no fixed 10:1 assumption; independent source timestamps and explicit skew tolerance are enforced before translation.
- SPY displacement-to-MES point translation accepts an explicit displacement input; the historical ~$2 SPY observation can be measured without hardcoding it as a MES target or prediction.
- Independent SPY/MES timestamp-skew gate with explicit tolerance and fail-closed result.
- Cash-index/MES basis measurement requiring source provenance, contract month, matching session IDs, and bounded timestamp skew.
- Explicit MES contract-window selector; rejects schedule gaps, overlaps, naive timestamps, and contracts at/past last trade. Schedule dates must be supplied from authoritative reference data.
- Provenance-bound dated MES session calendar: explicit session IDs are separate from broad session scopes (for example, a dated RTH session vs. the RTH scope); each window carries source URL, source as-of time, retrieval time, product, and provisional/final status. Provisional holiday windows fail closed by default; a caller must explicitly opt into provisional resolution. No holiday hours or recurring session schedule are fabricated.
- Evidence-only structural event model: TOUCH, BREAK, ACCEPTANCE, WALL_WEAKENING, CORRIDOR_OPEN, DISPLACEMENT, plus REJECTION, RECLAIM, RESET vocabulary.
- Sequence assessment detects incomplete, out-of-order, and contradictory-direction observations; it does not emit a trade signal.
- First-passage outcome ledger measures target-first, adverse-first, or unresolved outcomes from ordered price samples using explicitly supplied thresholds. Captures full-window MFE, MAE, actual samples examined, and passage evidence ID. OHLC intrabar order is not inferred.
- Parameterized recurrence analyzer clusters evidence-backed event outcomes by instrument, event signature, session, contract month, direction, thresholds, and units. Analysis window and minimum occurrence count are explicit inputs; it reports interarrival, outcome counts, MFE/MAE and evidence IDs without inferring an edge.
- Normalized market-data record contract for SPY, SPX, and MES trades/quotes/depth/index values; validates source IDs, timestamps, session IDs, contract month, quote integrity, duplicates, and explicit delivery-lag limits.
- Typed SPY/MES pairing adapter feeds synchronized pairs into level/displacement translation; typed SPX/MES pairing adapter feeds basis measurement. Session, contract, and timestamp mismatches are rejected or fail closed.
- Databento provider preflight scaffold: injected gateway, dataset metadata, explicit symbol resolution, exact-scope entitlement evidence, and fail-closed readiness. No SDK import or provider connection.
- Local append-only JSONL raw-event journal with SHA-256 hash chain, duplicate-ID rejection, fsync, and integrity verification. Not an independently witnessed custody service.
- Immutable research protocol requires explicit event parameters, recurrence window, minimum sample count, target/adverse distances, outcome horizon, session scope, validity window, and source reference. A canonical SHA-256 digest binds the declared parameter set; no detector defaults or strategy signal authority are provided.
- Protocol-bound recurrence runner now validates each observation against the frozen protocol instrument, event signature, target/adverse thresholds, units, broad session scope (independent of its dated session ID), and validity interval; it returns the exact protocol digest alongside recurrence summaries. Independent calls to the lower-level analyzer remain available for generic statistical use, but protocol evaluation uses the bound runner.
- Provenance metadata and explicit `execution_authority: false`.

## Calendar source contract

The CME Group Holiday and Trading Hours page is the authoritative reference entry point for Globex regular hours and holiday schedules: https://www.cmegroup.com/trading-hours. The page currently publishes a 2027 CME Globex holiday date-range schedule, but instructs users to select a specific date and filter by product to retrieve the corresponding trading-hours table. The broad annual date-range list is therefore not sufficient to populate exact MES open/close timestamps. CME also states that holiday schedules are subject to change and are usually finalized approximately two weeks before each holiday. Calendar ingestion must retain the product-filtered source result, retrieval timestamp, source/as-of date, and provisional/final state; never promote a date-range label into exact MES hours.

Source reviewed: 2026-12-31.

## Doctrine preserved

SPYGLITCH REEFREQUENCY remains the original SPY/options research doctrine. Its general loop remains OBSERVE → LOCATE → WAIT FOR MUTATION → WITNESS DISPLACEMENT → CAPTURE EVIDENCE → RESET. A wall is a concentration, not automatic support/resistance. TOUCH, BREAK, and ACCEPTANCE remain distinct states. The base observation layer is direction-neutral. The separately recorded weekly REEFREQUENCY overlay is bearish until disproven, prefers relief-rally rejection, and requires reclaim + hold + higher low before classifying a bullish reversal; absent confirmation, no trade. Keep that overlay separately versioned rather than silently embedding it in event detection. The November 5, 2026 SPY execution map is a dated single-session example, not a reusable threshold set or MES calibration. Historical ~$2 SPY displacement remains a research hypothesis, not a hardcoded MES target; target and adverse distances must be explicitly declared by each research protocol.

## Not implemented / not proven

- No actual paired market observations ingested; no data vendor or brokerage feed connected.
- No SPY options chain or depth feed connected.
- Calendar resolution logic is implemented, but no CME schedule ingestion or independent source verification is connected; dated session windows, holiday exceptions, finality status, and active-contract metadata must be ingested from authoritative reference data.
- Basis measurement exists, but no roll/basis history, carry model, or roll-adjustment policy has been validated.
- Recurrence calculation is implemented, but no real observations have been ingested; therefore no empirical recurrence rates, validated MES signals, backtest, or expectancy results exist.
- No order proposal, execution, or prop-firm adapter.
- Latest isolated local verification: 74/74 MES REEFREQUENCY tests passed; `compileall` and `git diff --check` passed. Full repository unittest discovery: 74 MES REEFREQUENCY tests passed; 2 unrelated existing test modules could not import because SQLAlchemy is not installed in the active Python 3.15.2 interpreter. No dependency installation was attempted.

## Next engineering gates

1. Founder-controlled provider credential/license gate: establish Databento access and confirm dataset entitlements; then ingest a small SPY, SPX, and active-MES sample.
2. Connect and independently verify authoritative CME session/holiday and contract reference data; populate dated session windows, track provisional-to-final revisions, and validate roll transitions.
3. Recontact exact original SPYGLITCH event thresholds and recurrence windows before implementing a detector; do not invent them.
4. Execute deterministic tests locally, then out-of-sample research including commissions, fees, slippage, and realistic fills.
