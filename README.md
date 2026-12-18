# Slop Doctor demo: Pantry

This repository shows what [Slop Doctor](https://github.com/reabdi/slop-dr) does to a small,
real codebase. Slop Doctor is a plugin for Claude Code. It checks a repository for the
guardrails that keep coding agents (and people) from breaking things, adds the missing ones, and
proves that changes work.

**Pantry** is the app used here. It tracks what is in your kitchen and when it goes out of date.

- `api/` is a small HTTP API in Python, using only the standard library and SQLite.
- `web/` is a TypeScript web page that talks to the API.

It is about 500 lines. It was written the way a coding agent often writes code: it works and it
has tests, but some of the checks that should protect it are missing. All data in this
repository is made up.

## What was missing at the start

Tag `before` is the app as it was handed over:

- Nothing checked the Python code for mistakes (no linter, no type checker).
- TypeScript's strict mode was off.
- The API had 8 tests, but CI never ran them.
- `AGENTS.md` said "never call `sqlite3.connect` directly", and one file already did.
- The page's Add button did not work, and no test noticed.

## The story, one branch per step

Each branch is one pull request, built on the branch before it. The numbers count the checks
that pass in each of Slop Doctor's three layers:

- **Layer 1**: the code itself (banned functions, module boundaries).
- **Layer 2**: automatic checks (linter, type checker, custom rules).
- **Layer 3**: verification (running the real software and keeping evidence).

| Branch | What happened | api: layer 1 / 2 / 3 | web: layer 1 / 2 / 3 |
|---|---|---|---|
| `before` (tag) | The app as handed over. | not checked | not checked |
| `01-audit` | First audit. Its top finding: "api: 2 test files, never run in CI". | 0/3, 0/4, 1/11 | 0/3, 4/7, 1/9 |
| `02-fix-gaps` | Adds a linter (Ruff) and a type checker (mypy) for the API, turns on strict TypeScript, and runs the API tests in CI. | 0/3, **5/7**, 2/11 | 0/3, **5/7**, 1/9 |
| `03-encode` | The `sqlite3.connect` rule from `AGENTS.md` becomes a real check. The one old use is recorded, so CI fails only on new ones. | **2/3**, **7/7**, 2/11 | **1/3**, 5/7, 1/9 |
| `04-verify-init` | Sets up verification for both parts: a request tool for the API, a browser driver for the page. Using the page in a real browser found a bug: the Add button saved nothing. | 2/3, 7/7, **8/12** | 1/3, 5/7, **9/10** |
| `05-prove` | Fixes that bug and proves the fix: every affected API call made on a running server, and the Add button clicked in a browser. Result: **proven**. | 2/3, 7/7, 8/12 | 1/3, 5/7, 9/10 |
| `05b-bad-change` | A bad change: a new endpoint that opens the database directly. Its tests pass and the normal lint passes, but Slop Doctor's check in CI rejects it. | 2/3, 7/7, 7/12 | 1/3, 5/7, 9/10 |

Why the Add button bug matters: all 8 API tests and all 3 page tests passed. The page and the API
run on different ports, so before sending new data the browser first asks the API for permission
(a "CORS preflight"). The API did not answer that question, so the browser never sent the data.
No test sends that question. Only using the page in a real browser showed it.

What CI prints for the bad change:

```text
NEW VIOLATIONS ruff TID251: 2 now, baseline 1
  api/pantry/stats.py: 1 (baseline 0), lines 8: `sqlite3.connect` is banned: Open SQLite with pantry.db.connect(), which creates the schema and sets the row factory.
  rule: Open SQLite with pantry.db.connect(), never sqlite3.connect directly, so the schema and row factory are applied.
```

Raising the recorded count to sneak it through is caught too:

```text
BASELINE GREW baseline for ruff TID251 grew from 1 to 2 since 05-prove
```

Left open on purpose at the end: no CODEOWNERS file, no API contract (Python's `http.server`
cannot generate an OpenAPI file), no end-to-end test suite for the page (its unit tests stand in,
so CI never opens it in a browser), and the "no Flask, no requests" rule in `AGENTS.md` is still
only text.

## See each step

Each branch starts from the one before it, so compare neighbours:

```bash
git diff before 01-audit          # what adopting Slop Doctor writes
git diff 01-audit 02-fix-gaps     # the fixes
git diff 02-fix-gaps 03-encode    # one rule from AGENTS.md turned into a check
git diff 03-encode 04-verify-init # verification for the API and the page
git diff 04-verify-init 05-prove  # the bug fix; its last commit carries a "proven" line
git diff 05-prove 05b-bad-change  # the change the check rejects
```

The commit messages say what each step did and why.

## Replay it yourself

You need git, Python 3.11 or newer, and Node 22. First try the audit on the starting state. It
writes nothing:

```bash
git switch --detach before
uvx --from git+https://github.com/reabdi/slop-dr slopdr audit --dry-run
```

Then install the plugin in Claude Code (its README says how) and run its skills in order:
`/slop-dr:audit`, `/slop-dr:encode`, `/slop-dr:verify-init`, `/slop-dr:prove`. Your results may
differ a little from the branches here.

To see the check reject the bad change:

```bash
git switch 05b-bad-change
pip install ruff==0.17.7
python3 .slop-dr/bin/check.py check --base-ref 05-prove    # exits 1
```

## Run the app

```bash
cd api && python3 -m pantry.server                 # API on http://127.0.0.1:8000
cd api && python3 -m unittest                      # API tests
cd web && npm ci && npm run build && npm test      # build and test the page
python3 -m http.server -d web 8080                 # then open http://127.0.0.1:8080
```

On `before` and the branches up to `04-verify-init`, the page lists items but its Add button
does nothing. `05-prove` fixes that.
