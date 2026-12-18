---
paths:
  - "api/pantry/export.py"
# Operations the standard setup cannot exercise, as "  - <operation>: <reason code>" lines under "unreachable:"; [] for none.
unreachable: []
---
# Export

## Operations
- export-csv: `GET /export.csv` returns 200 with `text/csv`: a header row `id,name,quantity,expires`, then one row per item in id order.

## How to call it
A person downloads it from the browser. No login. It opens the database read-only, so it never
creates the file; before anything is stored it returns the header row only.

## Driving it

```bash
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/export-csv-empty.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/create-item-ok.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/export-csv-ok.json
```

On a fresh server the first export is the header row alone; after the create it also holds the
new item.

## What usually misleads
- The export is read-only and does not go through `pantry.db.connect()` (see the TID251 baseline):
  it does not create the schema, so a database file made by another program, with no `items`
  table, fails here while every other route works.
