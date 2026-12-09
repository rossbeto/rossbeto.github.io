# Portfolio card: deposit-management

<!-- Local card (data/projects.yml, mode: local). -->

## Title
deposit-management: bank deposits tracked in Google Sheets

## Pitch
A personal finance tool in Google Apps Script that tracks term deposits across several bank accounts, applies what should happen at maturity, and reports on it, all inside one Google Sheet.
- Bank accounts with a floating balance (cash) and a deposit balance (money locked in deposits), in several currencies.
- Deposits with a rate, a duration and one of three maturity actions: withdraw, renew the principal, or renew both (compound).
- "Evaluate All Deposits" checks every active deposit and applies its maturity action; a deposit can also be withdrawn early, singly or in bulk.
- A history sheet records every realized interest event; dated snapshots record the total held per currency.
- Reports: a pie chart by account, a per-account report, a hierarchical report and a filtered history.
- A personal tool, built for my own use; the card describes the design only, with no real accounts or amounts.

## Media
- Custom menus in the sheet: Bank Accounts, Deposits, Validation, Snapshots, Reports.
- Deposits > View: a deposit with a circular progress indicator and its accrued interest.
- Deposits > Near Term Deposits: deposits close to maturity, with checkboxes for a bulk withdrawal.
- Validation > Validate End Dates: finds deposits whose end date doesn't match start plus duration, and fixes them.
- `npm run push`: flattens the source folders into `build/` and pushes it to the Apps Script project with clasp.

## Highlights
**Layers inside Apps Script**
- UI (dialogs in `HtmlService`, calling `google.script.run`), business logic, and data access over `SpreadsheetApp`.
- Every module is an IIFE with private `_` helpers, since Apps Script has no module system.
- Source lives in `dal/`, `bll/` and `ui/`; a small Node build flattens it, because Apps Script wants one flat project.
- Five sheets act as tables: accounts, deposits, history, snapshots, reports.

**Money rules**
- Simple interest per day or per month, rounded to two decimals.
- Adding months clamps to the end of the month (31 Jan + 1 month = 28 Feb), with plain date arithmetic to avoid timezone surprises.
- A history row stores what was credited: principal plus interest on withdraw, interest only on renew-principal, nothing on renew-both.
- An early withdrawal credits the full-term interest, as defined in the plan.
- Editing an account or a deposit warns when it would change the deposit balance.

**Snapshots**
- Fixed metadata columns for listing, plus one JSON column for the per-account data, so a new account doesn't change the sheet layout.
- Deleting a snapshot requires typing `delete` first.

**Lessons**
- Write a plan per feature before the code: each screen and rule was planned in `prompts/` and then built from that plan.
- Keep derived values derivable: total balance is computed on the fly, and a menu item recalculates deposit balances when they drift.
- A spreadsheet works as a small database only with strict schemas and one data-access layer that owns them.
- There are no automated unit tests: checks were manual, plus a script that checks deployment readiness.

## Tech stack
Google Apps Script (V8) · Google Sheets · HtmlService · Google Charts · JavaScript · Node.js (build and watch scripts) · clasp

## Links
- Repository: private for now; a walkthrough is available on request.
