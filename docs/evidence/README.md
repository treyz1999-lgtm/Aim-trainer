# Aim Trainer — headless evidence

Collected December 2, 2026. Existing app unchanged; baseline14dd4795cfdf8129cc4b8b824ff0b2dcb719a430, dirty=true. Existing untracked Docker/IDE files preserved/excluded.

Run from repo root: `.venv/Scripts/python.exe tools/measure.py`. Uses the actual imported Pygame app with SDL dummy video/audio drivers and existing pygame-ce2.5.8/Python3.14.6. No visible game window or physical audio is required. Dependencies were not changed. Raw assertions, scripted-frame states and timings in baseline-01.json.

## Results

- **33/33 checks pass**, including circle center/boundary/outside collision; grow/shrink expiry at radii10/30/80; marker expiry; reset; pause elapsed-time adjustment; five slider min/max/application cases; missing optional assets; arithmetic spawn bounds; actual main-loop settings/open/change/close, Esc reset and Quit events.
- Target lifetimes: radius10=100 updates, radius30=300, radius80=798. These are measured update counts. At an assumed30 vs60 updates/second, radius30 would last10 vs5 seconds; those durations are derived, not measured display FPS. Growth is frame-dependent.
- A controlled actual-loop overlap scenario produces **two target hits from one click**, because the click can remove both overlapping targets. Recorded behavior, not a player accuracy statistic or newly approved rule.
- Software update/draw trials at one and ten targets each have100 samples after10 warmups. Median roughly0.04/0.10ms and p95 roughly0.05/0.13ms on the SDL dummy backend. Raw values are authoritative. No target FPS cap applied in this micro-workload; do not convert this to achieved interactive FPS, physical click-to-display latency, sustained capacity or optimization gain.

Clock, event queue, mouse position, random spawn positions and absent assets are controlled in the harness. Real app functions/main loop execute; this is still headless scripted testing, not human UI validation. Spawn bounds are checked from the configured formula rather than statistical sampling of the RNG.

## Remaining optional checks

Physical-display frame times/FPS, real audio devices/corrupt assets, life-limit/game-over timing, multiple-clicks-in-one-frame/event-position semantics beyond the overlap scenario, sustained memory/reset behavior, clean packaging and Docker/CI remain separate. Missing-file guards do not prove corrupt-media handling. No actual gameplay hits/second or skill improvement claim.

Core evidence collected, user-authored core/AI-assisted settings ownership unchanged. Live KB/context ingestion is separate. No app feature fix, merge or deployment implied.
