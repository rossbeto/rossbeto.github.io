# Portfolio card: flight-price-scanner

<!-- Local card (data/projects.yml, mode: local). -->

## Title
flight-price-scanner: fare alerts from scheduled searches

## Pitch
A small Python job that checks an airline's public search pages on a schedule and writes a signal file when a fare falls in a target range.
- Rules in JSON: route, dates and a price range.
- A headless browser loads the search page; a parser extracts the prices.
- Every result is kept; a fare inside the range also writes a signal file.
- A personal tool, run at a low rate, for personal use.

## Media
- `scan --rules rules/sample_rule.json`: one scan now.
- `install --schedule daily --rules rules/sample_rule.json`: install it as a cron job.
- `signal/<ORIGIN>-<DESTINATION>-<PRICE>-<TIMESTAMP>.txt`: the file written when a fare is in range.

## Highlights
**Design**
- Separate layers: scraper, parser and persistence, each tested on its own.
- The cron entry is managed by the tool (install, list, remove), not by hand.

**Lessons**
- Scraping breaks when the page changes; keeping the parser separate makes the fix small.

## Tech stack
Python 3.11+ · uv · Playwright (Chromium) · cron · pytest

## Links
- Repository: private for now; a walkthrough is available on request.
