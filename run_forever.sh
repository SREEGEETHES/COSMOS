#!/bin/bash
export PATH="$HOME/.local/bin:$HOME/.opencode/bin:$PATH"
export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
export GOOGLE_CLOUD_PROJECT="absolute-codex-509711-u0"
export GOOGLE_CLOUD_LOCATION="global"
cd ~/cosmic-vedic
PRIMARY="google-vertex/gemini-3.1-pro-preview"
FALLBACK="google-vertex/gemini-2.5-pro"
ITERATION=1
touch PROGRESS.md QA_ISSUES.md loop.log

run_agent() {
  local PROMPT="$1"; shift
  opencode run "$PROMPT" -m "$PRIMARY" "$@" 2>&1 | tee -a loop.log
  if [ "${PIPESTATUS[0]}" -ne 0 ]; then
    echo ">>> primary model failed, falling back to $FALLBACK" | tee -a loop.log
    opencode run "$PROMPT" -m "$FALLBACK" "$@" 2>&1 | tee -a loop.log
  fi
}

while true; do
  if [ -f DONE.flag ]; then echo "DONE.flag found. Stopping." | tee -a loop.log; break; fi

  echo "=== ITER $ITERATION: BUILDER ===" | tee -a loop.log
  run_agent "You are the Lead Engineer (iteration $ITERATION) building Jyotish Cosmos. Obey SPEC.md strictly.
- No sudo; use .venv and nvm Node 20; never git push; commit locally at the end.
- Zero mock data: all positions from Swiss Ephemeris.
- Bilingual Tamil-first (ta) + English (en) across the UI and all 11 PDF sections.
- First fix EVERY open item in QA_ISSUES.md, then continue the next unfinished milestone (M0..M9).
- Run all tests/builds and record results in PROGRESS.md." -f SPEC.md -f PROGRESS.md -f QA_ISSUES.md

  echo "=== ITER $ITERATION: ASTRO VERIFIER ===" | tee -a loop.log
  run_agent "You are an independent Vedic-astrology calculation auditor (iteration $ITERATION). Do NOT add features.
Re-verify Section 10 gates G1-G6 by running tests and fresh cross-checks against pyswisseph and PyJHora with new random charts.
Check Lagna, nakshatra/pada boundaries, Navamsa mapping, Vimshottari balance and dates, aspects, chara karakas, functional roles.
Append every discrepancy with chart inputs, expected vs actual, and suspected cause to QA_ISSUES.md." -f SPEC.md -f PROGRESS.md

  echo "=== ITER $ITERATION: QA CRITIC ===" | tee -a loop.log
  run_agent "You are a skeptical first-time user and principal QA auditor (iteration $ITERATION). Do NOT add features.
Start backend and frontend in the background, exercise every endpoint and UI stage (Playwright screenshots incl. Tamil toggle and stereo mode),
generate the Tamil and English PDFs, and check against Section 7 and G7/G8: section order, beginner clarity, length >= 60 pages,
Tamil font rendering, layout, accessibility, console errors, performance.
Write a brutally honest prioritized list into QA_ISSUES.md. Create DONE.flag only if G1-G8 pass for 2 consecutive iterations.
Stop background servers afterward." -f SPEC.md -f PROGRESS.md

  git add -A && git commit -qm "iteration $ITERATION" 2>/dev/null
  ITERATION=$((ITERATION+1))
  sleep 10
done
