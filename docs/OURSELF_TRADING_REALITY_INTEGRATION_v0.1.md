# OURSELF Trading Reality Integration v0.1

## Standing

- Repository: situaedmilly/mt5TraderJawn
- Integration branch: feat/ourself-trading-reality-goldmicro-v0.1
- Contract: OURSELF.TRADINGCASE.v0.1
- Status: implementation candidate; branch-local, not merged or deployed.
- Execution authority: none granted by this integration.

## Existing substrate

The Trading Stack is a FastAPI / SQLAlchemy / Alembic / PostgreSQL backend. It separates signals, proposals, human reviews, manual journals, and MT5 bridge placeholders. This branch adds an initial read-only Founder Workspace shell, not a complete trading terminal.

GOLDSELFSCAN is a separate doctrine/evidence repository. GOLDMICRO reconstructs a known human execution process; it does not discover a gold edge or issue forward trade signals.

## Market-object invariant

- Broker XAUUSD data is execution truth.
- GC=F / COMEX futures is a standardized reconstruction reference.
- These objects must never be silently equated.
- Preserve broker symbol, reference symbol, source, timestamps, and prices separately.

## GOLDMICRO persistence

- app/services/goldmicro_adapter.py normalizes an autopsy into OURSELF.TRADINGCASE.v0.1.
- app/services/goldmicro_record.py validates minimum identity fields and creates a deterministic SHA-256 content digest.
- app/db/models/goldmicro_autopsy.py defines the PostgreSQL persistence model.
- alembic/versions/002_goldmicro_autopsies.py adds the append-oriented record table with unique source/source_trade_id identity.
- Source payload and normalized TradingCase are both retained as JSONB.
- No update/delete API is exposed by this integration.

The adapter always emits:
- case_type=RECONSTRUCTION
- decision.route=INSUFFICIENT_EVIDENCE
- decision.action=ABSTAIN
- authority.execution_authority=NONE

Counterfactual fields remain explicitly hypothetical. The adapter does not create a proposal, order, or execution.

No public write endpoint is exposed yet. The existing API has no authenticated principal or authorization dependency; adding an unauthenticated ingestion endpoint would create an avoidable integrity vulnerability. Persistent ingestion is held behind the identity/authorization implementation, not behind a founder approval gate.

## Founder Workspace behavior

The frontend reads existing health, signals, proposals, and heartbeat endpoints. It is intentionally read-only, uses textContent for API-provided values, and does not store credentials. It currently displays symbol IDs because the existing signals endpoint does not join instrument metadata.

## Known defects found during recontact

1. app/services/scanner.py contains hard-coded illustrative XAUUSD and EURUSD values and explicitly describes both scanners as stubs. These are not live market signals.
2. app/services/proposal_engine.py hard-codes 1% risk and 0.10 lot defaults. Its sizing function assumes a four-digit forex pip conversion. It is not safe as a universal instrument sizing engine.
3. app/api/routes/proposals.py allows proposal approval status mutation but does not establish authenticated approver identity.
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

Focused unit tests cover the adapter, content-addressed record builder, and instrument-aware risk sizing. Eleven earlier isolated tests passed before persistence additions. The persistence additions have not yet been executed against PostgreSQL. GitHub Actions has not reported a workflow run. No database migration has been applied and no production deployment has occurred.
