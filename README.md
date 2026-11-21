# Profit & Loss Generator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Enter revenue, COGS, operating expenses, other income, depreciation, interest and tax — get a proper P&L (gross profit, EBITDA, EBIT, PBT, PAT), margins, YoY comparison if two periods are entered, and warning flags. Indian FY (Apr–Mar) labels. Export CSV/print.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Definitions

- Gross profit = revenue − COGS
- EBITDA = gross profit − operating expenses + other income
- EBIT = EBITDA − depreciation
- PBT = EBIT − interest
- PAT = PBT − tax

Flags: negative gross margin; any expense line larger than revenue; net loss; operating expenses above gross profit. All figures come from the user's own inputs.

## Design generations

Method: main-researcher-system — Divergence → Convergence → Validation, with the
10-framework Pattern Library (Scientific Method, Design Thinking, TRIZ, First
Principles, Stage-Gate, Lean Startup, Biomimicry, Open Innovation, Osborn-Parnes
CPS, Heilmeier's Catechism). Dual-track evaluation: Sourced track (write code, run
tests, score objectively) for anything testable; Moonshot track (Heilmeier gate)
where no benchmark exists. No gut-feel architecture picks.

- **Generation 1 (divergence):** three candidate architectures — (A) server-rendered
  app + SQLite store, (B) static single page + localStorage, (C) pure CLI script.
  TRIZ contradiction: rich interactivity vs ₹0 hosting with zero backend. First
  Principles: the app is deterministic maths over user inputs — no server state is
  fundamentally required.
- **Generation 2 (convergence):** hybrid of (B)+(C), matching the existing U-STACK
  reference apps — stdlib-only Python HTTP server + pure-logic engine module +
  fully standalone client-side JS (same maths in both), localStorage + JSON file
  persistence. Stage-Gate pass: ₹0, no dependencies, deployable as a static Cloudflare
  Pages site, testable without a server.
- **Generation 3 (validation):** hardened variant — security headers (nosniff,
  SAMEORIGIN, CSP), strict input validation, all user-rendered output escaped,
  body-size cap, no secrets, no external CDN. Sourced-track validation: sim tests
  (real maths) + live-server HTTP tests, both run and passing; production-readiness
  audit applied (safe-coding-practices, code-review by hand, production-readiness
  gate: P0 = 0). Heilmeier gate: what it does, how it is done today (spreadsheets/
  manual), what is new (instant flags + exports), who cares (small-business owners),
  risks (wrong inputs → wrong outputs; mitigated by showing inputs back), cost ₹0.

### App-specific generations
- **Gen 1:** single-period P&L only (gross profit → PAT).
- **Gen 2:** two-period input with YoY growth % per line.
- **Gen 3 (chosen):** Gen 2 + flags layer (negative gross margin, expense line > revenue, net loss, opex > gross profit) + margins + CSV/print export. Validated by sim tests (sample: GP 400000, EBITDA 160000, PAT 83000; YoY revenue +25%).