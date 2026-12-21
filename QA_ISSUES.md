# QA Issues - Iteration 2

## NEEDS HUMAN
- We need golden chart JSON files under `tests/fixtures/golden/*.json` containing JHora outputs (with coordinates, time, and planet longitudes) for cross-checking in `test_verification_gates.py`. (Fails G1)
- **Environment Blocker**: Playwright headless browser fails to launch due to missing OS dependencies (`libnspr4.so`). Without this, we cannot automatically generate UI screenshots (stereo mode/Tamil toggle) or run WebXR smoke tests.

## PRIORITIZED LIST
(All Iteration 1 issues resolved.)

## ITERATION 2 DISCREPANCIES LOG
- **Nakshatra Pada Boundary Modulo Bug**: When a planet was placed at exactly a nakshatra boundary (e.g., 40.0 degrees, the start of Nakshatra 4), it resulted in Pada 5 instead of Pada 1. Expected: Pada 1, Actual: Pada 5. Cause: floating-point modulo (`40.0 % (360.0 / 27.0)`) yielded ~13.333333 due to division float errors, instead of 0.0. Fixed in `core.py` by calculating `degree_in_nak` using integer multiplication rather than `%`, and clamping `pada = min(4, pada)`.
- **Navamsa Boundary Bleed**: For degrees infinitesimally close to a sign boundary (e.g., 29.99999999 degrees in Aries), the Navamsa calculation `part_in_rasi` yielded 9 instead of 8. Expected: Aries Navamsa 9 (Sagittarius). Actual: Aries Navamsa 10 (Capricorn). Cause: `(degree_in_rasi * 108.0 / 360.0) + 1e-9` resulted in `>= 9.0`, pushing the Navamsa out of bounds. Fixed by clamping `part_in_rasi = min(8, part_in_rasi)`.
- **Golden File Verification (G1)**: JHora golden charts are missing. PyJHora is not installed. As a fallback, `tests/fixtures/golden/fallback_sample.json` was generated using PySwisseph directly to test the verification pipeline. Test passes using the fallback, but human verification against JHora is still required (noted in NEEDS HUMAN).
