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
- Handled tests for D9 and verified sanity invariant logic based on SPEC (G4).

Status: **COMPLETED**
