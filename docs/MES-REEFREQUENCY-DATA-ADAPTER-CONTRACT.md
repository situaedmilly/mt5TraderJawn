# MES REEFREQUENCY — Market Data Adapter Contract

**Status:** provider preflight scaffold and local raw journal implemented; no provider connected and no market data ingested.

## Required instruments

- SPY ETF: underlying price reference and (in a separate options adapter) original SPYGLITCH options observations.
- SPX cash index: cash-index reference for futures basis measurement.
- MES outright futures: active contract trades, quotes, and depth/order-book events.

## Normalized event envelope

Every normalized record must carry:

- instrument and event type (`trade`, `quote`, `depth`)
- exchange/source event timestamp and local receive timestamp, both timezone-aware
- source identifier and immutable source event ID
- explicit session identifier
- explicit MES contract month for every MES record
- price/size for trades; bid/ask for quotes; side, level, price and size for depth

Reject duplicate source event IDs, crossed quotes, invalid price/size fields, missing MES contract month, naive timestamps, receive-before-event timestamps, and delivery lag above an explicit configured threshold. The SPY/MES translation path additionally requires independent event timestamps and rejects pairs outside the explicit skew tolerance. Never silently repair timestamps or synthesize missing records.

## Candidate provider: Databento

Databento remains the leading candidate. The code now defines a provider gateway seam and Databento preflight adapter without importing the vendor SDK. Before a request can be considered ready, the injected gateway must return:

1. Dataset metadata containing the explicitly requested dataset.
2. A resolved, unambiguous provider symbol for every requested instrument.
3. Verified entitlement evidence matching the exact dataset, schema, and requested symbols.

Unknown/denied entitlement, missing metadata, unresolved symbols, or scope mismatch fail closed. The adapter does not select dataset IDs, symbology, schemas, dates, or contracts on the user's behalf. It does not create an account, read credentials, contact a provider, or submit a data request.

References:
- https://databento.com/docs/api-historical
- https://databento.com/futures
- https://www.cmegroup.com/solutions/market-tech-and-data-services/technology-vendor-services/databento

## Raw event journal

`RawEventJournal` stores the original JSON payload (not a normalized/reconstructed event) in append-only JSONL records. Each record carries sequence, source/event identity, receive timestamp, previous-record hash, and SHA-256 record hash. Appends flush and fsync the file; file mode is restricted to owner read/write on creation. Duplicate source/event IDs and detected chain tampering fail closed.

This is a local integrity mechanism, not an independently witnessed or tamper-proof custody service. It does not provide multi-process locking, signed receipts, remote replication, or institutional admission. Protect the journal directory and back it up independently.

## Cost and authority boundary

No account has been created, no API key has been supplied, no paid data request has been submitted, and no vendor agreement has been accepted. Databento introductory credits do not establish entitlement to every dataset or exchange license. Credential creation, any data-license acceptance, and spend beyond available credits remain founder-controlled actions.

## Ingestion stages

1. Resolve dataset availability, symbology, exchange entitlements and historical date range through provider metadata.
2. Request the smallest representative sample for SPY, SPX and one explicitly identified MES contract.
3. Normalize source event timestamps, receive timestamps, sessions, and contract identity.
4. Run schema, duplicate, timestamp-lag, quote-integrity and contract-month gates.
5. Persist immutable raw records before any feature calculation.
6. Derive synchronized SPY/MES pairs, SPX/MES basis pairs, event sequences, first-passage outcomes and recurrence summaries from the immutable raw layer.

## Non-goals

No execution API, broker credentials, order routing, or prop-firm integration is part of this adapter.
