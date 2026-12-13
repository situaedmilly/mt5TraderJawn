# MES REEFREQUENCY — Market Data Adapter Contract

**Status:** adapter contract only; no provider connected and no market data ingested.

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

Databento is the leading candidate for this implementation because its published coverage includes CME futures and equities, historical and live APIs, trades, top-of-book, depth, full order-book schemas, and time-series sampling. CME lists Databento as a market-data vendor supporting CME futures, options, Market by Order and Market by Price. Dataset IDs and symbol mappings must be resolved from provider metadata before any download; do not assume that a single dataset identifier covers SPY, SPX and MES.

References:
- https://databento.com/docs/api-historical
- https://databento.com/futures
- https://www.cmegroup.com/solutions/market-tech-and-data-services/technology-vendor-services/databento

## Cost and authority boundary

No account has been created, no API key has been supplied, no paid data request has been submitted, and no vendor agreement has been accepted. Databento advertises introductory data credits for new users, but those credits do not establish the user's entitlement to every dataset or exchange license. Credential creation, any data-license acceptance, and any spend beyond available credits remain founder-controlled actions.

## Ingestion stages

1. Resolve dataset availability, symbology, exchange entitlements and historical date range through provider metadata.
2. Request the smallest representative sample for SPY, SPX and one explicitly identified MES contract.
3. Normalize source event timestamps, receive timestamps, sessions, and contract identity.
4. Run schema, duplicate, timestamp-lag, quote-integrity and contract-month gates.
5. Persist immutable raw records before any feature calculation.
6. Derive synchronized SPY/MES pairs, SPX/MES basis pairs, event sequences, first-passage outcomes and recurrence summaries from the immutable raw layer.

## Non-goals

No execution API, broker credentials, order routing, or prop-firm integration is part of this adapter.
