#!/bin/bash
export PATH="$HOME/.local/bin:$HOME/.opencode/bin:$PATH"
export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
export GOOGLE_CLOUD_PROJECT="absolute-codex-509711-u0"
export GOOGLE_CLOUD_LOCATION="global"

cd ~/cosmic-vedic
ITERATION=1
touch PROGRESS.md QA_ISSUES.md loop.log

cleanup_bg() {
  pkill -f "uvicorn|vite" 2>/dev/null || true
}

run_phase() {
  local PHASE_NAME="$1"
  local PROMPT="$2"
  shift 2

  echo "=== ITER $ITERATION: $PHASE_NAME ($(date)) ===" | tee -a loop.log
  cleanup_bg

  # Run inside an isolated process group with a 15-min (900s) hard timeout so it NEVER hangs
  setsid timeout --kill-after=10 900 opencode run -m google-vertex/gemini-3.1-pro-preview "$@" "$PROMPT" 2>&1 | tee -a loop.log
  EXIT_CODE=${PIPESTATUS[0]}
  cleanup_bg

  if [ "$EXIT_CODE" -ne 0 ] && [ "$EXIT_CODE" -ne 124 ]; then
    echo ">>> 3.1 Pro error ($EXIT_CODE), running fallback gemini-2.5-pro..." | tee -a loop.log
    setsid timeout --kill-after=10 900 opencode run -m google-vertex/gemini-2.5-pro "$@" "$PROMPT" 2>&1 | tee -a loop.log
    cleanup_bg
  fi
}

while true; do
  if [ -f DONE.flag ]; then
    echo "=== DONE.flag CERTIFIED! JYOTISH COSMOS COMPLETE ===" | tee -a loop.log
    break
  fi

  run_phase "BUILDER" "
You are the Lead Engineer (iteration $ITERATION) building Jyotish Cosmos. Obey SPEC.md strictly.
- No sudo; use .venv and nvm Node 20; never git push; commit locally at the end.
- Zero mock data: all positions from Swiss Ephemeris.
- CRITICAL: Whenever you start any background server (uvicorn/vite), ALWAYS redirect I/O (nohup cmd >/tmp/app.log 2>&1 </dev/null &) and kill its PID before finishing so you never hang waiting for background jobs.
- Bilingual Tamil first (ta) + English (en) across UI and all 11 PDF report sections.
- First fix EVERY open item in QA_ISSUES.md, then continue the next unfinished milestone (M0..M9).
- Run all tests/builds and record results in PROGRESS.md." --file SPEC.md --file PROGRESS.md --file QA_ISSUES.md

  run_phase "ASTRO VERIFIER" "
You are an independent Vedic-astrology calculation auditor (iteration $ITERATION). Do NOT add features.
- Re-verify Section 10 gates G1-G6 by running tests and fresh cross-checks against pyswisseph and PyJHora with new random charts.
- Check Lagna, nakshatra/pada boundaries, Navamsa mapping, Vimshottari balance and dates, aspects, chara karakas, functional roles.
- Append every discrepancy with chart inputs, expected vs actual, and suspected cause to QA_ISSUES.md." --file SPEC.md --file PROGRESS.md

  run_phase "QA CRITIC" "
You are a skeptical first-time user and principal QA auditor (iteration $ITERATION). Do NOT add features.
- If starting backend/frontend in background, ALWAYS use: nohup cmd >/tmp/qa.log 2>&1 </dev/null & and kill the PID before exiting.
- Exercise every endpoint and UI stage (Playwright screenshots including Android VR stereo mode and Tamil toggle), generate the Tamil and English PDFs, and check against Section 7 and G7/G8 (all 11 sections in order, length >= 60 pages, Tamil font rendering, zero console errors).
- Write a brutally honest prioritized list into QA_ISSUES.md. Only create DONE.flag if G1-G8 pass for 2 consecutive iterations." --file SPEC.md --file PROGRESS.md

  git add -A && git commit -qm "Jyotish Cosmos iteration $ITERATION" 2>/dev/null || true
  ITERATION=$((ITERATION+1))
  sleep 5
done
