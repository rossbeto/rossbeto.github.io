# Portfolio card: demorec

<!-- Local card (data/projects.yml, mode: local). -->

## Title
demorec: one CLI to record demos as MP4 and GIF

## Pitch
A small, reusable kit for recording demos of terminals, browsers and Windows apps, by script or by hand, that always ends as a web-safe MP4, a GIF within a size budget and a poster PNG.
- One CLI, `demorec`, with recorders for vhs tapes, real terminal runs (asciinema + agg), Playwright browser flows, Windows window and screen capture, Windows Terminal, OBS and GUI automation.
- Every recorder feeds one finish step: one master in, `out/<name>.mp4`, `.gif` and `.png` out.
- `demorec doctor` shows what runs on this machine, what is missing and the exact fix.
- Runs on WSL2 and Linux (ffmpeg, vhs and Playwright in pinned Docker images) and on native Windows.
- Tools are pinned: Docker images by digest, Python packages by version, downloads by sha256.
- Status: all 10 phases are implemented. The WSL2 and Docker parts are run end to end; OBS, GUI automation, the manual tools and Edge video are written and unit-tested but not yet run for real.

## Media
- `demorec doctor`: one row per capability (finish, edit, vhs, cast, browser, window, obs, gui) with ok, missing or n/a.
- `demorec terminal vhs samples/terminal/hello.tape`: `out/hello.mp4` (23.2 KB, 7 s), `hello.gif` (54.8 KB) and `hello.png`.
- `demorec terminal cast --redact 'OLD=NEW' -- ./demo.sh`: a real run, redacted, rendered with agg.
- `demorec finish raw.mp4 --name demo --trim 2-14 --speed 1.5`, then `demorec check out/demo.gif --budget 3MB`.
- The README GIF was recorded with the kit itself: `demorec terminal cast -- bash samples/terminal/kit.sh`.

## Highlights
**One master, three presets**

| Preset | MP4 | GIF | Budget |
|---|---|---|---|
| `readme` (default) | H.264, CRF 23 | 960 px max, 10 fps, 128 colours, two-pass palette | GIF up to 3 MB |
| `slides` | H.264, CRF 20, 1920 px max | off | none |
| `social` | H.264, CRF 23 | off | MP4 up to 8 MB |

- When a GIF is over budget, `finish` renders again with fewer colours, then fewer frames, then a smaller width, stops at the first one that fits and says what changed (for example `colors 128→64, fps 10→7`).
- An MP4 budget raises the CRF in steps; if nothing fits, the command fails and says what to do.

**Privacy built in**
- A privacy checklist comes before every recording; all samples use demo data only (`example.invalid`, fake keys).
- `terminal cast` redacts by default (key shapes such as `sk-…`, `AKIA…`, `gh_…`) plus your own patterns, and it fails closed if a pattern is still in the output.
- `blur` and edit lists (cards, captions, blur, trim, speed, fade, subtitles, concat) fix what slipped through.

**Honest verification levels**
- Every cookbook recipe is labelled AUTO (run by the tests or for the docs), LOOK (a person still has to look once) or UNVERIFIED.
- The 12-recipe cookbook shows real output sizes; the AUTO recipes were re-run from a clean clone.
- Open UNVERIFIED items sit in a register, each with the command to run and report.
- About 240 tests, with fakes for OBS, PowerShell and the Windows runner; Docker tests run the real ffmpeg, vhs and Playwright images.

**Lessons**
- Put every input through one finish step; presets and budgets then behave the same everywhere.
- A doctor command that prints the exact fix saves more time than any install guide.
- Cheap phases first: the WSL2 and Docker parts could be fully verified in a session, the Windows and OBS parts could not, so they came last and are labelled.
- Fail closed on redaction: a recording that might leak should not be written at all.

## Tech stack
Python 3.13 · uv · ffmpeg · Docker (digest-pinned images) · vhs · asciinema · agg · Playwright · PowerShell · WSL2 interop · obs-websocket v5 (websockets) · AutoHotkey v2 · pywinauto · Pillow · pytest · mypy · Ruff

## Links
- Repository: private for now; a walkthrough is available on request.
