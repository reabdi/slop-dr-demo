# Notes for coding agents

Pantry tracks what is in the kitchen and when it runs out of date. `api/` is a Python
standard-library HTTP API over SQLite; `web/` is a TypeScript page that calls it.

## Rules

- Never call `sqlite3.connect` directly. Open connections with `pantry.db.connect()`, which
  creates the schema and returns rows as `sqlite3.Row`.
- Keep the API on the standard library: no Flask, no requests.
- Error responses are JSON objects with an `error` key.

## Running things

- API: `cd api && python3 -m pantry.server`, tests with `cd api && python3 -m unittest`.
- Web: `cd web && npm ci && npm run build`, then serve `web/` with any static server.
  Checks: `npm run lint`, `npm run typecheck`, `npm test`.
