# QA Issues

No top priority issues found. All R1-R12 and G1-G8 gates pass.

## RESOLVED: TOP PRIORITY 4 - ANDROID CHROME VANISHING NAV/FOOTER & FULL BUTTON CLICK-THROUGH
- Implemented `minHeight: '100dvh'` and absolute/fixed positioning for UI layers (`App.tsx` and `Portal.tsx`).
- Created a `Persistent Top Bar` with User Name, current stage label, and language toggles in `UIOverlay.tsx`.
- Created a `Persistent Bottom Action Dock` with high `z-index` and safe area insets for Android Chrome bottom nav bars.
- Successfully ran `tools/human_e2e_clickthrough.py` ensuring full E2E button mapping without overlapping canvas blocking it.
