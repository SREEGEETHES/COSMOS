content = """# QA Issues - Iteration 2

## NEEDS HUMAN
- We need golden chart JSON files under `tests/fixtures/golden/*.json` containing JHora outputs (with coordinates, time, and planet longitudes) for cross-checking in `test_verification_gates.py`. (Fails G1)
- **Environment Blocker**: Playwright headless browser fails to launch due to missing OS dependencies (`libnspr4.so`). Without this, we cannot automatically generate UI screenshots (stereo mode/Tamil toggle) or run WebXR smoke tests.

## PRIORITIZED LIST
(All Iteration 1 issues resolved.)
"""

with open("QA_ISSUES.md", "w") as f:
    f.write(content)
