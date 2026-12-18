---
paths:
  - "web/src/main.ts"
  - "web/src/expiry.ts"
  - "web/index.html"
# Entries the standard setup cannot exercise, as "  - <entry-name>: <reason code>" lines under "unreachable:"; [] for none.
unreachable: []
---
# Pantry page

## Sub-features
- show-items: the list shows every item as `<name> x<quantity>: <label>`, where the label reads `3 days left`, `expires today`, `expired 2 days ago` or `keeps`.
- use-soon: the line above the list names the items that expire within 3 days (expired ones too), or says `Nothing to use up this week.`
- add-item: the form adds an item through `POST /items` and the list shows it without a reload.

## How to get to it (user POV)
There is one page. A user opens `http://127.0.0.1:8080/`; the list and the use-soon line load at
once. The add form is below the list: Name (required), Quantity, Expires, and the Add button.
The API must be running on a fresh database (see `.claude/skills/verify-api/SKILL.md`).

## Driving it
The page has no test ids; use input names, element ids and the button's role and name.

show-items and use-soon: create an item through the API, then load the page.

```bash
python3 .claude/skills/verify-api/call.py .claude/skills/verify-api/requests/create-item-ok.json
control open /
control wait-settle
control eval '[...document.querySelectorAll("#items li")].map((li) => li.textContent)'
control eval 'document.querySelector("#soon").textContent'
```

The list holds `demo lentils x2: <n> days left`; the use-soon line says `Nothing to use up this
week.` because that item expires in 2030.

add-item:

```bash
control open /
control type 'input[name="name"]' 'demo rice'
control type 'input[name="expires"]' '2030-02-01'
control click 'role=button[name="Add"]'
control wait-settle
control eval '[...document.querySelectorAll("#items li")].map((li) => li.textContent)'
control open /
control wait-settle
control eval '[...document.querySelectorAll("#items li")].map((li) => li.textContent)'
```

After Add, the list holds `demo rice x1: ...` and the form is empty. The second read, after a
reload, is the side effect: the item was stored by the API, not only drawn.

## Gotchas
- Found when this map was written: the Add form saves nothing. The page (port 8080) and the API
  (port 8000) are different origins, so before the JSON `POST` the browser sends a CORS
  preflight, `OPTIONS /items`, and the API answers 501. The fetch fails with no message on the
  page; only reading the list again shows nothing was added. `call` and `curl` never send a
  preflight, so only the browser shows this.
- An empty list and the use-soon line can both look right on a page whose script never ran (a
  stale or missing `web/dist/`): check `doctor`'s freshness line first.
- Labels depend on today's date; drive with dates far in the future, or compare with `daysLeft`.
