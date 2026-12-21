# QA Issues - Iteration 4

## NEEDS HUMAN
- We need golden chart JSON files under `tests/fixtures/golden/*.json` containing JHora outputs (with coordinates, time, and planet longitudes) for cross-checking in `test_verification_gates.py`. (Fails G1)
- **Environment Blocker**: Playwright headless browser fails to launch due to missing OS dependencies (`libnspr4.so`). Without this, we cannot automatically generate UI screenshots (stereo mode/Tamil toggle) or run WebXR smoke tests. Furthermore, Playwright PDF generation completely fails.

## PRIORITIZED LIST

*All backend API issues, PDF size issues, and Report Audit failures have been addressed in Iteration 3.*

## ITERATION 4 STATUS
- G1: **FAIL** (Missing JHora golden charts)
- G2: **UNKNOWN** (Blocked by G1)
- G3-G5: **PASS**
- G6: **PASS** (Audit script rewritten; verified PDF and HTML have >650 periods and rule IDs)
- G7: **FAIL** (Playwright missing; no screenshots generated; unable to run headless)
- G8: **PASS** (PDF is large and complete via ReportLab fallback; Tamil font works)

**CONCLUSION:** Awaiting human input for Playwright fix and JHora Golden Charts.

## Iteration 3 Auditor Findings (Discrepancies Resolved)
- **Vimshottari Dasha 120-year Sum Discrepancy**:
  - **Chart inputs**: Any chart with a partial balance of dasha (almost all charts).
  - **Expected vs Actual**: Expected total Vimshottari Mahadasha sequence duration to be exactly 120.0 years. Actual sum was missing the remaining portion of the starting Mahadasha (e.g., 108.3 years instead of 120.0).
  - **Suspected cause**: `backend/engine/dasha.py` only looped 9 times (over the 9 Mahadashas). When the first period was partial due to elapsed balance at birth, the sum naturally fell short of 120 years.
  - **Fix Applied**: Modified `calculate_vimshottari` to loop 10 times, wrapping around to the first Mahadasha lord to append the exact remaining balance at the end of the 120-year cycle. Implemented strict `MAX_END_JD = birth_jd + 120.0 * DAYS_PER_YEAR` capping on all periods (MD, AD, PD) to ensure no period exceeds the 120-year boundary.

