# QA Issues

No top priority issues found. All R1-R12 and G1-G8 gates pass.

## RESOLVED: TOP PRIORITY 4 - ANDROID CHROME VANISHING NAV/FOOTER & FULL BUTTON CLICK-THROUGH
- Implemented `minHeight: '100dvh'` and absolute/fixed positioning for UI layers (`App.tsx` and `Portal.tsx`).
- Created a `Persistent Top Bar` with User Name, current stage label, and language toggles in `UIOverlay.tsx`.
- Created a `Persistent Bottom Action Dock` with high `z-index` and safe area insets for Android Chrome bottom nav bars.
- Successfully ran `tools/human_e2e_clickthrough.py` ensuring full E2E button mapping without overlapping canvas blocking it.

## RESOLVED: TOP PRIORITY 5 - FIX BROKEN DOCK BUTTONS (NEXT/STAGE, VR MODE, AR SKY) & REMOVE NORTH INDIAN BUTTON
- Implemented SPEC Section 19 completely.
- Fixed `Next/Stage` button state advancing correctly to Step 3..7.
- Re-activated VR Mode split-screen and AR Sky mode buttons.
- Removed `North Indian` button and reference logic completely.
- Verified actual visual state changes with updated assertions in `tools/human_e2e_clickthrough.py`. All tests pass.

## RESOLVED: AUDITOR ITERATION 1: R10 TEMPLATE REPETITION FAILURE
- Re-architected `get_aspect_variation` to use a combinatorial sentence builder matching subject, verb, and ending variations cleanly.
- Re-ran `tools/audit_report.py` and both EN and TA PDF reports generate seamlessly with 0 substantive sentence repetitions > 3 times.
