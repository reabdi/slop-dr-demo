---
paths:
  - "api/pantry/items.py"
  - "api/pantry/server.py"
  - "api/pantry/db.py"
# Operations the standard setup cannot exercise, as "  - <operation>: <reason code>" lines under "unreachable:"; [] for none.
unreachable: []
---
# Items

## Operations
- health: `GET /health` returns 200 with `{"status": "ok"}`.
- list-items: `GET /items` returns 200 with a JSON list, soonest expiry first, items that keep last.
- create-item: `POST /items` returns 201 with the stored item and its `id`; 400 with `$.error` when `name` is missing or `quantity` or `expires` is malformed.
- get-item: `GET /items/{id}` returns 200 with the item; 404 with `$.error` for an unknown id.
- delete-item: `DELETE /items/{id}` returns 204; 404 with `$.error` for an unknown id.
- preflight: `OPTIONS` on any path returns 204 with `Access-Control-Allow-Methods` and `Access-Control-Allow-Headers`, so the page on another port may send a JSON `POST` or a `DELETE`.

## How to call it
The page in `web/` calls `GET /items` and `POST /items` from the browser. No login. Start the
server on a fresh database, as the skill's "How to launch" says, so the first item created gets
id 1.

## Driving it
Run in this order, from the repository root (create first, so id 1 exists for get and delete):

```bash
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/health.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/preflight-items.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/create-item-ok.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/create-item-invalid.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/list-items-ok.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/get-item-ok.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/get-item-missing.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/delete-item-ok.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/get-item-deleted.json
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/delete-item-missing.json
```

Create returns 201 with `$.id`; the list then holds it; get returns it. After the delete, the
same id returns 404 (`get-item-deleted.json`): that read-back is the side effect to check.
The preflight returns 204 and its exchange lists the `access-control-allow-*` header names (`call`
records header names, not values; the unit test checks the values). The real check is the page:
drive `add-item` in `.claude/skills/verify-web/references/pantry-page.md`.

## What usually misleads
- `curl` and `call` never send a preflight on their own, so every route can pass here while the
  page's `POST` is refused. Only the browser shows that.
- A server started on an old database file: ids are not 1, so get and delete return 404 and look
  like a bug. Start on a fresh file.
- Validation lives only in `items.validate`; the page's form also checks `name`, so the browser
  never shows the 400 path. Drive it here instead.
