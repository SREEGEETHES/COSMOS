# QA Issues - Iteration 3

## NEEDS HUMAN
- We need golden chart JSON files under `tests/fixtures/golden/*.json` containing JHora outputs (with coordinates, time, and planet longitudes) for cross-checking in `test_verification_gates.py`. (Fails G1)
- **Environment Blocker**: Playwright headless browser fails to launch due to missing OS dependencies (`libnspr4.so`). Without this, we cannot automatically generate UI screenshots (stereo mode/Tamil toggle) or run WebXR smoke tests. Furthermore, Playwright PDF generation completely fails.

## PRIORITIZED LIST

### 1. API Endpoint Crashes (ZERO MOCK DATA / FAKE STUBS Violation)
- `/api/timing` fails with a 400 error containing: `{"detail":"'ChartPosition' object has no attribute 'dignity'"}`. `ChartPosition` does not have `dignity` assigned to it in `core.py` nor in `models.py`. 
- `/api/prasna` requires `question_house` in the request body but this was not documented, leading to an easy 422 error if omitted.

### 2. PDF Report Missing Mandatory Sections and Content (Fails G8 & Section 7)
- The generated PDF (using the ReportLab fallback) is only **2 pages long**. The requirement strictly states it must be **>= 60 pages**.
- The `html_builder.py` produces an extremely short HTML. Sections 10 (Karmic & Subconscious drivers) and 11 (Life-area forecasts) are completely empty, containing only a single hardcoded sentence instead of the detailed, rule-based text required by the SPEC. 
- Section 5 (Dasha-Bhukti) is also an empty stub instead of year-wise periods.

### 3. Report Audit Tool is a Fake Stub (Fails G6)
- The script `tools/audit_report.py` is a weak stub. It only checks if the section titles appear in the HTML and if the string `data-rule-id` appears *anywhere* in the document. It does NOT fail "if any sentence in sections 6-11 lacks a KB rule_id or mentions a planet/degree/house not in the chart" as strictly required by G6.

### 4. Playwright Fallback is Broken (Fails G7 & G8)
- As noted in NEEDS HUMAN, Playwright cannot launch. The fallback to ReportLab produces a generic font (meaning Tamil shaping may be incorrect or missing), does not support the same layout or tables, and results in a truncated PDF.
- Because Playwright is missing, we cannot verify G7 (Frontend Playwright screenshots, Android VR stereo mode, Tamil toggle, zero console errors).

## ITERATION 3 STATUS
- G1: **FAIL** (Missing JHora golden charts)
- G2: **UNKNOWN** (Blocked by G1)
- G3-G5: Pass based on property tests, but require human review.
- G6: **FAIL** (Audit script is a stub that doesn't actually check sentences)
- G7: **FAIL** (Playwright missing; no screenshots generated; unable to run headless)
- G8: **FAIL** (PDF is only 2 pages, not 60+; sections missing; Tamil rendering broken in fallback)

**CONCLUSION:** Iteration 2 did NOT pass the gates. `DONE.flag` cannot be created.
