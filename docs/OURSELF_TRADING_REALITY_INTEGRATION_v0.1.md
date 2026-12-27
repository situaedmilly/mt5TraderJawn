# OURSELF Trading Reality Integration v0.1

## Standing

- Repository: situaedmilly/mt5TraderJawn
- Integration branch: feat/ourself-trading-reality-goldmicro-v0.1
- Contract: OURSELF.TRADINGCASE.v0.1
- Status: implementation candidate; branch-local, not merged or deployed.
- Execution authority: none granted by this integration.

## Existing substrate

The Trading Stack is a FastAPI / SQLAlchemy / Alembic / PostgreSQL backend. It separates signals, proposals, human reviews, manual journals, and MT5 bridge placeholders. The base-branch README had no frontend; this branch adds an initial read-only Founder Workspace shell. It is not yet a complete trading terminal.

GOLDSELFSCAN is a separate doctrine/evidence repository. GOLDMICRO reconstructs a known human execution process; it does not discover a gold edge or issue forward trade signals.

## Market-object invariant

- Broker XAUUSD data is execution truth.
- GC=F / COMEX futures is a standardized reconstruction reference.
- These objects must never be silently equated.
- Preserve broker symbol, reference symbol, source, timestamps, and prices separately.

## Adapter behavior

app/services/goldmicro_adapter.py maps a GOLDMICRO_TRADE_AUTOPSY.v0.1 payload into a TradingCase envelope. It preserves the full source payload and separates execution truth from reference truth.

The adapter always emits:
- case_type=RECONSTRUCTION
- decision.route=INSUFFICIENT_EVIDENCE
- decision.action=ABSTAIN
- authority.execution_authority=NONE

Counterfactual fields remain explicitly hypothetical. The adapter does not create a proposal, order, or execution.

## Founder Workspace behavior

The frontend reads the existing health, signals, proposals, and heartbeat endpoints. It is intentionally read-only, uses textContent for API-provided values, and does not store credentials. It currently displays symbol IDs because the existing signals endpoint does not join instrument metadata.

## Known defects found during recontact

1. app/services/scanner.py contains hard-coded illustrative XAUUSD and EURUSD values and explicitly describes both scanners as stubs. These are not live market signals.
2. app/services/proposal_engine.py hard-codes 1% risk and 0.10 lot defaults. Its sizing function assumes a four-digit forex pip conversion. It is not safe as a universal instrument sizing engine.
3. app/api/routes/proposals.py allows proposal approval status mutation but does not establish an authenticated approver identity in the reviewed route.
4. app/main.py configures wildcard CORS with credentials. This must be narrowed before production exposure.
5. The README describes PostgreSQL 16 while the wider OURSELF runtime doctrine prefers repository-owned PostgreSQL 17. Reconcile deployment target before production migration.
6. app/services/mt5_client.py is an interface stub. No live MT5 bridge is established by this repository snapshot.

## Integration rules

- Never promote stub scanner output to observed market evidence.
- Never treat a proposal as an order.
- Never treat approval as fill.
- Never treat a broker acknowledgement as a completed trade.
- Never treat retrospective GOLDMICRO reconstruction as a forward recommendation.
- Keep live execution disabled until a separately verified execution bridge, identity, risk controls, and receipts exist.

## Verification

Focused tests cover the GOLDMICRO adapter and instrument-aware risk sizing. Local isolated validation passed 11 tests and Node syntax validation. Repository CI has not yet reported a run. A GitHub branch write is not equivalent to a deployed or production-verified system.
