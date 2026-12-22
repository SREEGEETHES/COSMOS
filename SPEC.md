# PRODUCT: "Jyotish Cosmos" (ஜோதிட பிரபஞ்சம்) – Bilingual Tamil/English Gamified AR/VR Vedic (South Indian) Astro-Psychology App + Detailed PDF Report

## 0. VISION & LANGUAGE
A web app that teaches South Indian Vedic astrology + astro-psychology. Default language is Tamil (ta) with an instant English (en) toggle.
The user enters birth details and then PLAYS through an interactive 3D/AR/VR experience (NOT a 360 video) standing at the centre of their own birth sky.
They then get a very long, plain-language PDF report (Tamil or English). Audience: complete beginners who know zero astrology.
Every claim in the report must cite the exact planet, degree, sign, house, aspect, nakshatra, or dasha that causes it.

## 1. HARD RULES
1. NO sudo. Python deps in .venv. Node via nvm (Node 20). Stay inside ~/cosmic-vedic.
2. ZERO MOCK DATA / FAKE STUBS. All positions come from Swiss Ephemeris (pyswisseph, files in ./ephe, Moshier fallback).
   No hardcoded chart JSON in app code. Test fixtures live ONLY under tests/fixtures and are labelled as fixtures.
   Isolate the ephemeris behind backend/engine/ephe_adapter.py so another engine can be swapped in for commercial release
   (pyswisseph is AGPL; document this in docs/SOURCES.md).
3. Never git push. Commit locally each iteration (git add -A && git commit). The human pushes later.
4. Never claim determinism. UI and report carry a clear disclaimer: reflective/educational tool; not medical, legal, or
   financial advice; astrology is a belief-based framework.
5. Every phase must end with passing tests, a PROGRESS.md entry, and a git commit.
6. When ALL acceptance criteria in Section 12 pass for 2 consecutive full iterations, create file DONE.flag and stop.

## 2. STACK (open source)
- Backend: Python 3.11+, FastAPI, pyswisseph, timezonefinder, geonamescache (offline city search), pydantic, pytest.
  Cross-check oracle (tests only): PyJHora and independent hand formulas.
- Frontend: Vite + React + TypeScript, three, @react-three/fiber, @react-three/drei, @react-three/xr, zustand,
  framer-motion, gsap, postprocessing (bloom). Procedural shaders for sky/nebula/planets (no heavy texture downloads).
- i18n: Tamil default, English toggle, for UI, quizzes, lesson cards and the PDF. Fonts (Noto Sans Tamil, Inter, Cinzel) must be
  downloaded into ./fonts and served locally (no runtime CDN dependency).
- VR/AR modes:
  1. Cardboard / phone-in-VR-glasses stereo mode: dual-eye split-screen viewport, DeviceOrientation gyroscope head tracking
     (with iOS permission prompt handling), and a 1.5-second GAZE RETICLE: staring at a planet orb selects it, no controllers needed.
  2. WebXR immersive-vr and immersive-ar (Android Chrome + ARCore, Meta Quest browser).
  3. Fallbacks: iOS/no-WebXR gyroscope + camera "AR sky" mode, and a desktop mouse-orbit mode.
  Budget: 60fps on mid-range Android phones and Quest (low poly, instancing, adaptive quality).
- PDF: Playwright Chromium (HTML->PDF) installed in user space with embedded Tamil + Latin fonts and inline SVG charts;
  ReportLab fallback if Chromium system libs are missing (no sudo available). Verify Tamil shaping renders correctly.
- Narrative: deterministic RULE ENGINE + bilingual knowledge base JSON (backend/kb/*.json) written from classical sources
  (BPHS, Jaimini Upadesa Sutras, Phaladeepika, Saravali, Prasna Marga). Each rule stores source, rule_id, ta and en text.
  Optional LLM polishing must be OFF by default so output is reproducible.
- HTTPS for device testing: do NOT install tunnels yourself; document in README: cloudflared tunnel --url http://localhost:5173

## 3. ASTRONOMICAL / ASTROLOGICAL CORE (backend/engine) – MUST BE EXACT
- Sidereal zodiac, Lahiri ayanamsa (swe.SIDM_LAHIRI). True Rahu node; Ketu = (Rahu+180) mod 360. Planets: Sun..Saturn, Rahu, Ketu.
- Input: name, gender, DOB, time (seconds optional), place (search -> lat/lon/tz). Handle historical tz/DST correctly via
  timezonefinder + zoneinfo (include old Indian-time edge cases); convert to UT; Julian Day via swe.julday.
  Show the resolved tz offset to the user for confirmation.
- Ascendant/Lagna: whole-sign houses (South Indian standard); also compute equal-house bhava madhya for reference.
- Retrograde flag, speed, combustion (documented orbs), dignity (Exalted, Moolatrikona, Own, Friend, Neutral, Enemy,
  Debilitated), Vargottama, Gandanta.
- Rasi chart (D1) and Navamsa (D9) with correct sign-pada mapping. Optional: D10, D7, D4, D12.
- Nakshatra (27 x 13°20') and Pada (3°20') for every planet and Lagna; nakshatra lord via Vimshottari order.
- Vimshottari Dasha: 120-year cycle from Moon's nakshatra balance; Mahadasha > Antardasha > Pratyantara with exact dates
  (365.2425-day year, state the convention). Year-wise table for age 0..100+.
- Graha Drishti: all planets 7th; Mars 4,8; Jupiter 5,9; Saturn 3,10; Rahu/Ketu 5,9 (flag as school-dependent).
  Compute exact aspect degrees AND orbs ("which planet sees you from what degree"), including aspects on Moon-sign (Rasi) and Lagna.
- Relationships: natural (Naisargika) + temporary (Tatkalika) -> five-fold (Panchadha Maitri) for every planet pair.
- Functional roles per LAGNA: Subha Karaka, Papa Karaka, Yogakaraka (kendra+trikona lord), Maraka (2nd/7th lords/occupants),
  Badhaka (11th for movable, 9th for fixed, 7th for dual lagnas) and Badhakesh. Document the rule used for each.
- Jaimini 7 Chara Karakas (Atmakaraka, Amatyakaraka, Bhratrukaraka, Matrukaraka, Putrakaraka, Gnatikaraka, Darakaraka) by
  degree-within-sign; Rahu excluded in the 7-karaka scheme (8-karaka toggle); tie handling documented; Karakamsa reading.
- Sthira Karakas (BPHS fixed significators) with placement, dignity and aspects in THIS chart.
- Bhava Karakas for all 12 houses: how each is placed and what it signals.
- Karmic & subconscious drivers: Rahu/Ketu axis by house and nakshatra, Atmakaraka, Gulika/Mandi, 12th and 8th houses,
  Moon nakshatra, Arudha Lagna; each with remedies (mantra, charity, behavioural practice; gemstones only as a cautious
  traditional note). Remedies are framed as optional traditional practices.
- Transits (Gochara) for the "now" window: Saturn (Sade Sati from natal Moon), Jupiter, Rahu/Ketu, from Moon and Lagna.
- Prasna (Horary): chart cast for the moment/place of the question; analyse Prasna Lagna, lagna lord, Moon sign+nakshatra,
  relevant house, aspects, Arudha, Gulika; output Yes / Delayed / No-with-conditions with reasons from KB rules.
  Optional KP 1-249 number mode.

## 4. "PUSH vs SLOW" TIMING MODEL (document in docs/TIMING_MODEL.md)
For every Dasha/Bhukti compute a transparent score from: functional nature of the lords, dignity, house placement
(kendra/trikona/dusthana), aspects received, lord-to-lord relationship, and transit support.
Label each period GREEN (take calculated risks, push), AMBER (steady), RED (slow down, avoid urgency/greed/impulsive moves).
Break down by life area: career, business, love, family, travel, spiritual, with exact date ranges and SPECIFIC reasons
(e.g. "Jupiter MD / Venus AD: Jupiter 5th lord in 10th at 12°14' aspects Lagna ..."). Show the contributing factors list, never a bare number.

## 5. FRONTEND EXPERIENCE (gamified, not a video) – stages
1. Birth & Language Portal: cinematic cosmic UI, Tamil default + English toggle, city autocomplete, timezone confirmation.
2. Cosmic Arrival: user stands inside a procedural universe with the real sidereal sky at birth: 12 rasi sectors, 27 nakshatra arcs,
   planets as glowing orbs at exact longitudes; 360° look-around (drag / gyro / cardboard stereo / XR head tracking).
3. Anchors: user "claims" two anchors: MOON/Rasi (mind, emotional self) and LAGNA (body/atma-vessel), with teaching cards in ta/en.
4. Who sees you: aspect beams from planets to the anchors with exact degree labels; gaze/tap a planet -> lesson card
   (what it is, why it sees you from that house, its psychological meaning).
5. Allies & Challengers: GREEN arrows on the most supportive planets for THIS chart; RED arrows on the most difficult ones;
   explainable on gaze/tap, with selection logic from Sections 3/4.
6. Time Tunnel: fly along the Dasha timeline; sky coloured GREEN/AMBER/RED by period; user can stand at any date.
7. Gamification: XP, levels (Observer > Seeker > Jyotishi), quizzes using the user's own chart, badges, progress ring,
   a Learn codex (planets/signs/nakshatras/houses), interactive South Indian square chart (fixed signs, Lagna marked) + North Indian toggle.
8. Report unlock: download the PDF (Tamil or English), also available directly via a button.
- UI quality bar: dark cosmic theme, bloom, particle dust, nebula shaders, smooth camera moves, WCAG AA contrast, reduced-motion
  setting, mobile responsive, <3s first meaningful paint on desktop, instanced particles, LOD.

## 6. API (FastAPI)
POST /api/chart, /api/dasha, /api/aspects, /api/roles, /api/prasna, /api/timing, /api/report/pdf; GET /api/places?q=, GET /api/health.
Pydantic schemas, input validation, clear errors, rate limiting. No user data persisted unless the human enables it (then SQLite, documented).

## 7. PDF REPORT (very long, beginner-friendly, Tamil/English; ORDER IS MANDATORY)
Cover + how-to-read page + disclaimer, then:
1. User details given (and resolved lat/lon/timezone/ayanamsa/JD).
2. Charts: South Indian Rasi chart with nakshatra per planet + Navamsa chart.
3. Prasna (Prasna chart + reading).
4. Planet Positions table: Planet | Degree | Rasi | Rasi Lord | Nakshatra | Nakshatra Lord (+ pada, house, retro, dignity).
5. Dasha-Bhukti with year-wise time periods and GREEN/AMBER/RED labels.
6. The 7 Chara Karakas: planet, what it represents, personality pattern, astro-psychology reading.
7. Sthira Karakas: placement in this chart and psychological pattern.
8. Functional roles: Subha, Papa, Yogakaraka, Maraka, Badhaka – what each does, psychologically and practically.
9. Bhava Karakas: planets, character, how it reflects in life.
10. Karmic & Subconscious drivers with roles, effects and remedies.
11. Life-area forecasts: career | business | love | family | travel | spiritual – exact time windows and the planetary signatures
    (degree, house, aspect, dasha lord) that explain the highs and lows.
Appendix: glossary, method & sources, calculation conventions, limitations.
STYLE: a beginner must follow "Planet X is at D°M' in sign S (house H), seen by Y from Z°, therefore in this period you may
experience ...". Explain every term the first time. Target 60+ pages with real per-planet, per-house, per-period depth, no filler.

## 8. REPO LAYOUT
backend/ (engine, api, kb, report), frontend/ (src, public), tests/ (unit, golden, e2e), docs/ (METHODOLOGY.md, TIMING_MODEL.md,
SOURCES.md, CONVENTIONS.md), tools/, ephe/, fonts/, PROGRESS.md, QA_ISSUES.md, README.md, run scripts.

## 9. MILESTONES
M0 Scaffold repo, tooling, venv, frontend build, Tamil fonts, health check, docs skeleton.
M1 Ephemeris + time/place engine, D1/D9, nakshatra/pada, houses; unit tests.
M2 Vimshottari (MD/AD/PD) + year table; tests vs hand calcs and PyJHora.
M3 Aspects, relationships, dignity, functional roles, Chara/Sthira/Bhava karakas, karmic drivers.
M4 Timing model + life-area forecasts + transits + Prasna.
M5 Bilingual KB + narrative rule engine (all 11 sections, beginner language, cited rules).
M6 PDF generation (Playwright, ReportLab fallback), visual QA via rendered page PNGs, Tamil shaping check.
M7 Frontend: all stages, gamification, charts, desktop + gyro AR + Android cardboard stereo gaze mode.
M8 WebXR VR/AR modes (Immersive Web Emulator / headless Playwright smoke tests), performance pass.
M9 Hardening: security, validation, accessibility, error states, docs, README with run + tunnel instructions.

## 10. VERIFICATION GATES (replaces "zero flaws")
- G1 Golden charts: tests/fixtures/golden/*.json supplied by the human (JHora outputs). If none exist, write clearly labelled fixtures
  using a SECOND independent method and request human golden charts under NEEDS HUMAN in QA_ISSUES.md.
- G2 Cross-check: longitudes within 0.01° of direct pyswisseph calls; compare with PyJHora where comparable; any mismatch >0.05°
  must be explained in docs/CONVENTIONS.md.
- G3 Invariants: houses 1..12 unique; nakshatra-lord cycle correct; dasha lengths sum to 120y; Ketu=Rahu+180; each planet in exactly
  one rasi/nakshatra/pada; chara karakas ordered by degree.
- G4 Sanity: 2000-01-01 12:00 UT, tropical Sun ~280.37°, Lahiri ayanamsa ~23.86°, sidereal Sun ~256.5° (Sagittarius).
- G5 Property tests over 1,000 random births (1900-2050, many latitudes incl. high latitude and DST edges): no exceptions, no NaN, report builds.
- G6 Report audit: tools/audit_report.py fails if any sentence in sections 6-11 lacks a KB rule_id or mentions a planet/degree/house not in the chart.
- G7 Frontend: npm run build clean, Playwright screenshots of every stage (incl. Tamil and stereo mode), no console errors, Lighthouse perf >= 80.
- G8 PDF: >= 60 pages, all 11 sections present in order, no overflowing tables, fonts embedded, Tamil renders correctly.

## 11. NON-STOP OPERATING MODE
Each iteration: read PROGRESS.md and QA_ISSUES.md; fix every open QA issue first; then advance the next milestone; run the full test suite;
update PROGRESS.md; git commit locally. Never hard-code to make tests pass; never delete failing tests.
If blocked by something needing the human (golden charts, license choice, device testing), write it under "NEEDS HUMAN" in QA_ISSUES.md and continue.

## 12. ACCEPTANCE CRITERIA
All gates G1-G8 pass; all 11 report sections generated for 5 diverse sample charts in Tamil and English; all frontend stages work in desktop,
gyro and stereo modes; WebXR session starts under emulator without errors; README explains install/run/test; DONE.flag created.

## 13. DONE.flag POLICY (OVERRIDE)
DONE.flag may be created ONLY if: (a) tests/unit/test_real_golden.py exists and passes against the REAL chart; (b) the 1,000-random-birth
test exists and passes; (c) no fake rule_ids, placeholder text, mock data or padding filler exists anywhere in backend/ (grep for
"mock", "DEFAULT", "padding"); (d) QA_ISSUES.md has no open TOP PRIORITY items. Otherwise keep working. Never claim a gate passed
unless you ran it in this iteration.

## 15. REPORT CONTENT BLUEPRINT (depth rules, beginner teaching style)
Every section opens with a short "What is this?" primer in plain words (assume the reader knows zero astrology), then chart-specific content.
Every finding follows this 5-part pattern, written as normal sentences, never as a template repeated with names swapped:
  FACT (planet, sign, exact degree, house, nakshatra+pada, retrograde/combust, dignity) ->
  SEEN BY (which planets aspect it, from which house and degree) ->
  MEANING (astro-psychology: what pattern of mind/behaviour this creates) ->
  TIMING (which Dasha/Bhukti activates it, with dates) ->
  PRACTICE (optional behavioural advice, then optional traditional remedy).
Each planet, house and role gets its OWN text built from different rules; two planets must never get the same sentences.

Section 1 User details: the input table, then 5 short paragraphs explaining Lagna, Rasi, Nakshatra, ayanamsa, house system in plain words,
  and a plain-language summary of the person's three anchors: Lagna sign+lord, Moon sign+nakshatra, Sun sign.
Section 2 Charts: South Indian Rasi chart and Navamsa chart (inline SVG), a "how to read this chart" box, and one paragraph per
  occupied house in the Rasi chart.
Section 3 Prasna: chart for the question moment, Lagna, Moon, relevant house lord, verdict Yes/Delayed/No-with-conditions, reasons in sentences.
Section 4 Planet table plus one paragraph for EACH of the 9 grahas: dignity, friends/enemies in this chart, who aspects it, what it does psychologically.
Section 5 Dasha: life-timeline table (age and year), colour-coded; then 1 paragraph per Mahadasha (why it is GREEN/AMBER/RED), and a detailed
  Antardasha table for the current and next 2 Mahadashas with a reason sentence for each. Pratyantara only for the current Antardasha.
Section 6 Chara Karakas: 7 entries (Atmakaraka to Darakaraka), each 2-3 paragraphs: what the role means, this planet's placement,
  Karakamsa reading for the Atmakaraka, and what pattern it creates in relationships/work/inner life.
Section 7 Sthira Karakas: one entry per fixed significator (Sun father/soul, Moon mother/mind, Mars siblings/courage, Mercury intellect,
  Jupiter wisdom/children, Venus love/comfort, Saturn discipline/longevity), each with its placement, dignity and aspects in THIS chart.
Section 8 Functional roles: a table of Subha/Papa/Yogakaraka/Maraka/Badhaka for this Lagna with the rule used, then a paragraph per role-planet
  explaining what it helps, what it disturbs, and in which Dasha that shows up.
Section 9 Bhava Karakas: 12 houses, each: sign, lord, lord's placement, occupants, aspects, the natural karaka planet and how it sits, and what it reflects.
Section 10 Karmic and Subconscious drivers: Rahu/Ketu axis, Atmakaraka, Moon nakshatra, 8th and 12th houses, Gulika/Mandi, Arudha Lagna,
  each with the psychological pattern, how it shows up, and optional remedies (behavioural first, traditional second).
Section 11 Life-area forecasts: SIX areas (career, business, love, family, travel, spiritual). For each: the houses and planets used
  (career 10th/Sun/Saturn, business 7th/10th/11th/Mercury, love 5th/7th/Venus, family 2nd/4th/Moon, travel 3rd/9th/12th/Rahu, spiritual
  9th/12th/Ketu/Jupiter), then a dated list of GREEN/AMBER/RED windows for the next 15 years, each with its planetary reasons, and a plain
  "push" or "slow down" guidance sentence.
Appendix: glossary (every term used), method and sources, conventions (Lahiri, mean node, whole-sign houses, 365.2425-day year), limitations.
Tamil report: same structure and depth, written naturally (not machine-literal), with correct Tamil planet, sign and nakshatra names.
Length: let the content decide; 50-90 real pages is expected. Never pad. Never repeat a paragraph.

## 14. REPORT HONESTY OVERRIDE
A report with repeated template sentences, blank chart pages, missing sections or raw code names is a FAILED report, whatever the page count.
DONE.flag requires the real-chart reports (reports/real_sreegeethesh_en.pdf and _ta.pdf) to pass tools/audit_report.py as described in R10 of QA_ISSUES.md.

## 16. SITE V2 - VISUAL AND INTERACTION OVERHAUL (human rejected the current look on a real phone)
Seen on phone: black screen, tiny flat dots, name drawn dark-on-black, buttons cut off, no degrees, no arrows, nothing tappable.
16.1 REAL PLANETS: download NASA-based textures into frontend/public/textures (Solar System Scope 2k, CC BY 4.0, from https://solarsystemscope.com; fallbacks: https://github.com or Wikimedia Commons): sun, moon, mercury, venus, mars, jupiter, saturn + ring alpha, milky way sky. Verify each file opens as an image. Record sources/licence in docs/SOURCES.md and show credits in-app.
  Spheres >= 64 segments, textured standard material, Sun = emissive + corona + bloom, Saturn with textured ring, Moon lit by the Sun direction.
  Rahu/Ketu have no body: dark translucent orbs with a glowing node glyph. Milky Way skybox + drifting dust.
16.2 SCALE: planets big enough for a 390px phone (>=48px idle, ~40% screen height when focused; artistic scale is fine). Show 12 glowing rasi sectors with sign names, 27 nakshatra ticks, Lagna horizon marker, Moon marker. User stands at the centre.
16.3 TOUCH/GAZE: tap or gaze any planet -> camera glides to it -> bottom-sheet card in Tamil/English: sign, exact degree, house, nakshatra+pada, retro, dignity, who aspects it, 3 short lines on what it does to the user, why it is friend/challenger. Works with touch, gyro, stereo (1.5s gaze) and WebXR ray.
16.4 DEGREE LABELS always visible on every planet ("Saturn 26°20′ Gemini · H6"), drawn as canvas-texture sprites so they render in stereo and WebXR.
16.5 ARROWS: pulsing 3D GREEN arrow above each ally, RED above each challenger, with legend and tap-to-explain; aspect beams from planets to the Moon and Lagna anchors with degree labels.
16.6 GUIDED GAME: top progress "Step 3 of 7", one clear instruction line, big Next button, XP and badges kept.
16.7 UI: mobile-first 390x844 and 360x800; text contrast WCAG AA (names and titles light on dark); actions in a bottom dock with icons and labels, none clipped; tap targets >= 44px; no horizontal overflow; Tamil font features correct.
16.8 VISUAL VERIFICATION: Playwright screenshots at 390x844 for every stage in tests/screenshots/v2/. OPEN each image, and write one honest line per stage in PROGRESS.md. Flat dots on black = FAIL. Automated checks: contrast, overflow, button boxes inside viewport, 9 planet labels present.

## 17. REPORT V2 - DESIGN (human rejected the current look)
Reference pack is in reference/ (reference_report.pdf, .html, build.py, page-1..5.png). LOOK at the PNGs, then copy the design system into backend/report/html_builder.py for ALL sections: A4 pages; cover with zodiac wheel and three anchor cards; numbered section headers; card-style details; the SVG South Indian chart code from build.py (merged centre, gold Lagna corner, planet dots, degrees) for D1, and D9 with signs only; planet table with the same columns; finding cards with FACT / SEEN BY / IT SEES / MEANING / TIMING / PRACTICE; colour-coded dasha timeline and antardasha tables with reasons; consistent footer. No plain text dumps. No page under 40% full except cover and chart pages. Never split a finding card or table row across pages. Tamil version uses the same design with embedded Tamil fonts.
Verify: rasterize 8+ pages of the real-chart EN and TA PDFs, LOOK at them, compare with the reference PNGs, write verdicts in PROGRESS.md.

## 18. MOBILE NAVIGATION & END-TO-END HUMAN CLICK-THROUGH FIX (Android Chrome Bug)
Human tested on Android Chrome (`390x844`): right after entering birth details and submitting, the navigation bar and footer bar vanished completely, trapping the user with no way to open AR, VR Stereo, WebXR, or download the PDF.
18.1 PERSISTENT BOTTOM DOCK & HEADER (`100dvh` Android Chrome Fix):
  - Never use `100vh` for full-screen mobile containers (Android Chrome's URL bar pushes `100vh` footers off-screen). Use `100dvh` (`min-height: 100dvh; height: 100dvh; overflow: hidden`) and `position: fixed; bottom: 0; left: 0; right: 0; z-index: 9999; padding-bottom: env(safe-area-inset-bottom)`.
  - Once birth details are submitted, keep a **Persistent Top Bar** (User Name, Tamil/English toggle, Language pill) and a **Persistent Bottom Action Dock** ALWAYS visible across ALL stages (Stages 2 to 8) with crisp, tappable buttons (`>= 44px` height, `z-index: 9999`):
    1. `Next / Stage` (advances through Cosmic Arrival -> Anchors -> Aspects -> Allies/Challengers -> Time Tunnel -> Quiz)
    2. `VR Mode` (launches Cardboard Stereo Split-Screen + 1.5s Gaze Reticle)
    3. `AR Sky` (launches Camera + Gyroscope AR Sky view)
    4. `2D Chart` (opens South Indian Square Raasi + Navamsa modal/drawer)
    5. `PDF Report` (downloads the full Tamil/English PDF immediately at any time)
  - Make sure WebGL `<canvas>` has `pointer-events: auto` ONLY inside its container (`z-index: 1`) and NEVER overlaps or blocks clicks on the top header, planet bottom-sheet card (`z-index: 50`), or bottom dock (`z-index: 9999`).
18.2 MANDATORY HUMAN CLICK-THROUGH SCRIPT (`tools/human_e2e_clickthrough.py`):
  - Write a Playwright script emulating an Android phone (`390x844`, `is_mobile=True`, `has_touch=True`) that acts like a real human user:
    1. Opens the home page, switches language between Tamil and English, fills in real birth details (Name, DOB, Time, City autocomplete), and taps Submit.
    2. Asserts that after submission, BOTH the top header and bottom dock exist, are visible, have `bounding_box().y + height <= 844`, and are not covered by the 3D canvas.
    3. Taps EVERY button in the bottom dock and guided stages one by one: advances through all stages, taps a 3D planet to verify the bottom-sheet astro-psychology card opens and closes cleanly, opens `VR Mode` (verifying stereo split-screen renders and has an Exit VR button), opens `AR Sky`, opens `2D Chart`, and clicks `PDF Report` (verifying HTTP 200 PDF download).
    4. Fails immediately if ANY button is off-screen, unclickable, throws a JS console error, or returns a 4xx/5xx API error.

## 19. REAL PHONE BUG FIXES - WORKING BOTTOM DOCK & SOUTH INDIAN ONLY (Human Tested on Android)
Human tested on a real Android phone: the page loads, but tapping `Next / Stage`, `VR Mode`, and `AR Sky` in the bottom dock does NOTHING, and there is an unwanted `North Indian Chart` button inside the 2D Chart view.
19.1 WORKING BOTTOM DOCK BUTTONS (`Next / Stage`, `VR Mode`, `AR Sky`):
  - Audit and fix the `onClick` / `onPointerUp` handlers and state transitions for EVERY button in the bottom dock (`frontend/src/`):
    1. **`Next / Stage` button**: Must visibly advance the active guided stage (`Stage 2 Cosmic Arrival -> Stage 3 Anchors -> Stage 4 Aspects -> Stage 5 Allies/Challengers -> Stage 6 Time Tunnel -> Stage 7 Quiz`), updating the top progress badge ("Step X of 7"), camera focus, and instruction card immediately on tap.
    2. **`VR Mode` button**: Must immediately switch the viewport into **Cardboard Split-Screen Stereo VR Mode** (dual left/right WebGL viewports side-by-side + center gaze reticle + gyroscope head-tracking + visible `Exit VR` button at top-left). Must work over BOTH `http://` and `https://` without silently failing if `navigator.xr` is unavailable.
    3. **`AR Sky` button**: Must immediately activate **AR Sky Mode** (using device orientation/gyroscope + rear camera feed if HTTPS permission is granted, OR an automatic seamless **Gyroscope Magic-Window Sky Mode** fallback over HTTP with a clear status toast—never a dead/unresponsive click).
  - Ensure `touch-action: manipulation` and `z-index: 9999` on the bottom dock so mobile Chrome registers single taps instantly without 300ms delay or WebGL canvas interception.
19.2 REMOVE NORTH INDIAN CHART BUTTON:
  - Completely remove the `North Indian Chart` button, toggle, and placeholder component from the 2D Chart modal/drawer and everywhere in `frontend/src/`. Show ONLY the authentic **South Indian Square Chart** (Rasi D1 + Navamsa D9 tabs).
19.3 E2E ASSERTION OF ACTUAL STATE CHANGE (`tools/human_e2e_clickthrough.py`):
  - Update `tools/human_e2e_clickthrough.py` to assert NOT just that buttons are clicked, but that:
    - Tapping `Next / Stage` changes the visible step text from `Step 2` to `Step 3` (and through `Step 7`).
    - Tapping `VR Mode` renders the dual stereo VR viewports and `Exit VR` button.
    - Tapping `AR Sky` activates AR/Gyro Sky mode visibly.
    - Opening `2D Chart` shows the South Indian chart and asserts `count("North Indian") == 0`.

## 19. REAL PHONE BUG FIXES - WORKING BOTTOM DOCK & SOUTH INDIAN ONLY (Human Tested on Android)
Human tested on a real Android phone: the page loads, but tapping `Next / Stage`, `VR Mode`, and `AR Sky` in the bottom dock does NOTHING, and there is an unwanted `North Indian Chart` button inside the 2D Chart view.
19.1 WORKING BOTTOM DOCK BUTTONS (`Next / Stage`, `VR Mode`, `AR Sky`):
  - Audit and fix the `onClick` / `onPointerUp` handlers and state transitions for EVERY button in the bottom dock (`frontend/src/`):
    1. **`Next / Stage` button**: Must visibly advance the active guided stage (`Stage 2 Cosmic Arrival -> Stage 3 Anchors -> Stage 4 Aspects -> Stage 5 Allies/Challengers -> Stage 6 Time Tunnel -> Stage 7 Quiz`), updating the top progress badge ("Step X of 7"), camera focus, and instruction card immediately on tap.
    2. **`VR Mode` button**: Must immediately switch the viewport into **Cardboard Split-Screen Stereo VR Mode** (dual left/right WebGL viewports side-by-side + center gaze reticle + gyroscope head-tracking + visible `Exit VR` button at top-left). Must work over BOTH `http://` and `https://` without silently failing if `navigator.xr` is unavailable.
    3. **`AR Sky` button**: Must immediately activate **AR Sky Mode** (using device orientation/gyroscope + rear camera feed if HTTPS permission is granted, OR an automatic seamless **Gyroscope Magic-Window Sky Mode** fallback over HTTP with a clear status toast—never a dead/unresponsive click).
  - Ensure `touch-action: manipulation` and `z-index: 9999` on the bottom dock so mobile Chrome registers single taps instantly without 300ms delay or WebGL canvas interception.
19.2 REMOVE NORTH INDIAN CHART BUTTON:
  - Completely remove the `North Indian Chart` button, toggle, and placeholder component from the 2D Chart modal/drawer and everywhere in `frontend/src/`. Show ONLY the authentic **South Indian Square Chart** (Rasi D1 + Navamsa D9 tabs).
19.3 E2E ASSERTION OF ACTUAL STATE CHANGE (`tools/human_e2e_clickthrough.py`):
  - Update `tools/human_e2e_clickthrough.py` to assert NOT just that buttons are clicked, but that:
    - Tapping `Next / Stage` changes the visible step text from `Step 2` to `Step 3` (and through `Step 7`).
    - Tapping `VR Mode` renders the dual stereo VR viewports and `Exit VR` button.
    - Tapping `AR Sky` activates AR/Gyro Sky mode visibly.
    - Opening `2D Chart` shows the South Indian chart and asserts `count("North Indian") == 0`.
