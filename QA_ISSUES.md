# QA Issues - Iteration 1

## NEEDS HUMAN
- We need golden chart JSON files under `tests/fixtures/golden/*.json` containing JHora outputs (with coordinates, time, and planet longitudes) for cross-checking in `test_verification_gates.py`. (Fails G1)
- **Environment Blocker**: Playwright headless browser fails to launch due to missing OS dependencies (`libnspr4.so`). Without this, we cannot automatically generate UI screenshots (stereo mode/Tamil toggle) or run WebXR smoke tests.

## PRIORITIZED LIST

### 1. Blocker: PDF Generation is severely incomplete (Fails G8 & Section 7)
- `build_html_report` in `html_builder.py` completely misses the 11 mandatory sections. It only loops through rule narratives. No charts, no tables, no life-area forecasts.
- The ReportLab fallback for PDF generation (triggered when Playwright fails) outputs a single line of text (`c.drawString(100, 750, text_content)`). It does not meet the >= 60 pages requirement and completely breaks the report formatting.

### 2. Critical: Hardcoded Mock Data in API (Fails Rule 2)
- `/api/timing` in `main.py` is hardcoded to return `{ "score": 3, "color": "GREEN" }`. It completely ignores the `compute_timing_score` function in `timing.py`. Must be replaced with dynamic calculations.

### 3. Critical: Incomplete Knowledge Base & Missing Audit Script (Fails M5 & G6)
- `backend/kb/rules.json` contains only 5 rules. It needs to comprehensively cover all planets, houses, dashas, and karakas as per classical texts (BPHS, Phaladeepika, etc.).
- `tools/audit_report.py` is entirely missing from the repository.

### 4. High: Dependency Conflicts & Frontend Types
- `postprocessing@6.39.6` requires `three < 0.188.0` but `three@0.188.0` is installed. Currently requires `--legacy-peer-deps` to install.
- TypeScript errors in `ChartModal.tsx` and `CosmicScene.tsx` were fixed locally during this iteration (e.g., missing `controlMode` in store), but further UI functionality must be thoroughly tested.

### 5. High: Invariants & House Calculation (Fails G3)
- `test_verification_gates.py` states that whole sign house array is not fully implemented ("We didn't fully implement whole sign house array yet. We have cusps.").

*(Note: The floating point precision bug with `//` division in `calculate_chart_position` and `transit.py` was fixed in this iteration using `math.floor`.)*
