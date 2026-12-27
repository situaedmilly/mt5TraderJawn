# Founder Trading Workspace

Read-only browser workspace for the existing Trading Stack API.

## Run locally

From the repository root:

1. Start the Trading Stack API using the repository setup instructions.
2. Serve this directory with a static HTTP server, for example:
   python -m http.server 4173 --directory frontend
3. Open http://localhost:4173
4. Set the API base URL to the API origin, normally http://localhost:8000.

The API currently exposes health, signals, proposals, and heartbeat reads used by this workspace.

## Connection

The API can also be selected with the query parameter:

http://localhost:4173/?api=http://localhost:8000

No API keys or credentials are collected or stored by this frontend.

## Standing and limitations

- Read-only interface. It does not approve proposals or place orders.
- Signal records are historical application records, not proof of live market data.
- The current scanner functions contain illustrative stub values.
- The MT5 client remains a placeholder.
- The workspace shows the bridge as STUB until a separately verified bridge exists.
- The interface displays symbol IDs because the current signals API does not return joined instrument metadata.
- The frontend uses textContent for API-provided values rather than inserting API strings as HTML.

This is a founder-workspace foundation, not a production trading terminal.
