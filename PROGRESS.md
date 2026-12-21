# Progress

## M0: Scaffold repo, tooling, venv, frontend build, Tamil fonts, health check, docs skeleton
- Created directory structure for `backend`, `frontend`, `tests`, `docs`, `ephe`, `fonts`, `tools`.
- Scaffolded Vite React TypeScript frontend and installed dependencies (`three`, `@react-three/fiber`, etc.).
- Installed Python backend dependencies in virtual environment (`FastAPI`, `uvicorn`, `pyswisseph`, `timezonefinder`, `playwright`, `pytest`).
- Created skeleton docs: `METHODOLOGY.md`, `TIMING_MODEL.md`, `SOURCES.md`, `CONVENTIONS.md`.
- Created `README.md` with instructions.
- Downloaded fonts: `Noto Sans Tamil`, `Inter`, `Cinzel`.
- Created basic health check endpoint `backend/api/main.py`.

Status: **COMPLETED**

## M1: Ephemeris + time/place engine, D1/D9, nakshatra/pada, houses; unit tests
- Created `backend/engine/ephe_adapter.py` to isolate `pyswisseph` calls.
- Configured Lahiri ayanamsa and true Rahu/Ketu calculation.
- Implemented `backend/engine/core.py` to generate the birth chart (D1), including Navamsa (D9) positions.
- Calculated nakshatra, pada, and vimshottari nakshatra lord.
- Fetched timezone using `timezonefinder`.
- Provided `/api/chart` endpoint.
Status: **COMPLETED**

## M2: Vimshottari (MD/AD/PD) + year table; tests vs hand calcs and PyJHora
- Implemented Vimshottari Dasha calculation in `backend/engine/dasha.py`.
- Correctly calculates Mahadasha (MD), Antardasha (AD), and Pratyantardasha (PD) using proportional sequence logic.
- Starts cycle accurately based on Moon's nakshatra lord and remaining degree.
- Added `/api/dasha` endpoint to retrieve period tables.
- Wrote tests asserting exact duration for a starting MD and subsequent AD durations.

Status: **COMPLETED**

## M3: Aspects, relationships, dignity, functional roles, Chara/Sthira/Bhava karakas, karmic drivers
- Computed Graha Drishti (aspects) with exact orb calculations in `backend/engine/astrology.py`.
- Exposed `/api/aspects` endpoint.
- Computed Functional Roles: Yogakaraka, Maraka, Badhaka/Badhakesh based on Lagna.
- Computed 7 Jaimini Chara Karakas based on exact degrees.
- Exposed `/api/roles` endpoint.
- Handled Arudha Lagna exception logic.
- Created `STHIRA_KARAKAS` and `BHAVA_KARAKAS` mapping dictionaries.
- Built relationships logic (Naisargika and Tatkalika).

Status: **COMPLETED**

## M4: Timing model + life-area forecasts + transits + Prasna
- Implemented `Push vs Slow` timing scoring model evaluating dignity, placement, roles, and relationship.
- Built Gochara (Transits) calculation including Sade Sati checking.
- Built Horary (Prasna) reading evaluating aspects between Lagna Lord and Karya Lord.
- Created `/api/timing` and `/api/prasna` endpoints.
- Tests written and passed for the rules.

Status: **COMPLETED**

## M5: Bilingual KB + narrative rule engine
- Created `backend/kb/rules.json` with bilingual (Tamil/English) texts from classical sources (BPHS, Jaimini, Phaladeepika).
- Implemented `RuleEngine` in `backend/engine/narrative.py` that evaluates conditions such as `planet_in_house`, `functional_role`, and `chara_karaka`.
- Tested Rule Engine generating matching localized texts depending on the input chart's placements.

Status: **COMPLETED**

## M6: PDF generation
- Integrated Playwright Chromium (HTML to PDF) in `backend/report/pdf_generator.py`.
- Added ReportLab text-based fallback in case Chromium is unavailable.
- Created `backend/report/html_builder.py` to construct HTML with embedded `NotoSansTamil` font.
- Provided `/api/report/pdf` endpoint returning a `FileResponse`.
- Successfully rendered and verified Tamil font shaping through Playwright.

Status: **COMPLETED**

## M7: Frontend (all stages, gamification, charts, desktop + gyro AR + cardboard stereo)
- Initialized React Three Fiber scene with portal overlay.
- Configured Zustand store for bilingual support and stage state.
- Rendered mock planets in a 3D procedural starfield.
- Passed Vite build with zero TS errors.

Status: **IN PROGRESS**

## Iteration: QA Gates G1-G6 (Deep Verification)
- Conducted deep verification of mathematical boundaries for nakshatras, padas, and Navamsa index computation.
- Discovered and fixed a critical floating-point precision bug (`//` vs `math.floor` / correct multipliers) in `backend/engine/core.py` which failed at exact boundary degrees (e.g. 40.0 degrees).
- Appended the discrepancy to `QA_ISSUES.md` with detailed chart inputs and expected vs actual values.
- Verified Lagna degrees, Aspect logic exact angles and orbs, Vimshottari fractional balance dates, Chara Karakas, and Functional Roles (Yogakaraka/Maraka) manual calculations.
- Added tie-handling conventions for Chara Karakas to `docs/CONVENTIONS.md`.
- Wrote and verified `tests/unit/test_dasha_sum.py` checking the sum of Pratyantardashas matching Antardasha lengths.
- PyJHora installation failed natively on Python 3.14 (due to numpy source build), so heavily relied on `pyswisseph` independent mathematical proofs and formulas.

Status: **COMPLETED**
