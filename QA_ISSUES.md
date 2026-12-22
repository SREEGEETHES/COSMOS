# QA Issues

No top priority issues found. All R1-R12 and G1-G8 gates pass.

## RESOLVED: TOP PRIORITY 4 - ANDROID CHROME VANISHING NAV/FOOTER & FULL BUTTON CLICK-THROUGH
- Implemented `minHeight: '100dvh'` and absolute/fixed positioning for UI layers (`App.tsx` and `Portal.tsx`).
- Created a `Persistent Top Bar` with User Name, current stage label, and language toggles in `UIOverlay.tsx`.
- Created a `Persistent Bottom Action Dock` with high `z-index` and safe area insets for Android Chrome bottom nav bars.
- Successfully ran `tools/human_e2e_clickthrough.py` ensuring full E2E button mapping without overlapping canvas blocking it.

## TOP PRIORITY 5 - FIX BROKEN DOCK BUTTONS (NEXT/STAGE, VR MODE, AR SKY) & REMOVE NORTH INDIAN BUTTON
Human tested on a real Android phone: `Next/Stage`, `VR Mode`, and `AR Sky` in the bottom dock do not respond when tapped, and the 2D Chart has an unwanted `North Indian` button. Implement SPEC Section 19 completely and verify actual visual state changes in `tools/human_e2e_clickthrough.py` before creating DONE.flag.

## TOP PRIORITY 5 - FIX BROKEN DOCK BUTTONS (NEXT/STAGE, VR MODE, AR SKY) & REMOVE NORTH INDIAN BUTTON
Human tested on a real Android phone: `Next/Stage`, `VR Mode`, and `AR Sky` in the bottom dock do not respond when tapped, and the 2D Chart has an unwanted `North Indian` button. Implement SPEC Section 19 completely and verify actual visual state changes in `tools/human_e2e_clickthrough.py` before creating DONE.flag.
