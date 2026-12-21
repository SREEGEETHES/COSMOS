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

  for MODEL in "google-vertex/gemini-3.1-pro-preview" "google-vertex/gemini-2.5-pro" "google-vertex/gemini-3-flash-preview" "google-vertex/gemini-2.5-flash"; do
    echo ">>> Trying model: $MODEL" | tee -a loop.log
    setsid timeout --kill-after=10 900 opencode run -m "$MODEL" "$@" "$PROMPT" 2>&1 | tee -a loop.log
    EXIT_CODE=${PIPESTATUS[0]}
    cleanup_bg
    if [ "$EXIT_CODE" -eq 0 ]; then
      return 0
    fi
    echo ">>> $MODEL hit rate limit or error ($EXIT_CODE), cooling down 45s before next fallback..." | tee -a loop.log
    sleep 45
  done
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
- CRITICAL: Whenever you start any background server (uvicorn/vite), ALWAYS redirect I/O (nohup cmd >/tmp/app.log 2>&1 </dev/null &) and kill its PID before finishing.
- Fix EVERY remaining item R1-R12 in TOP PRIORITY 2 of QA_ISSUES.md first, generating reports/real_sreegeethesh_en.pdf and reports/real_sreegeethesh_ta.pdf.
- Run all tests/builds and record results in PROGRESS.md." --file SPEC.md --file PROGRESS.md --file QA_ISSUES.md

  run_phase "ASTRO VERIFIER" "
You are an independent Vedic-astrology calculation auditor (iteration $ITERATION). Do NOT add features.
- Re-verify Section 10 gates G1-G6 and R1-R12 report audit rules (tools/audit_report.py) on reports/real_sreegeethesh_en.pdf and reports/real_sreegeethesh_ta.pdf.
- Append any discrepancy to QA_ISSUES.md." --file SPEC.md --file PROGRESS.md

  run_phase "QA CRITIC" "
You are a skeptical first-time user and principal QA auditor (iteration $ITERATION). Do NOT add features.
- Rasterize pages of reports/real_sreegeethesh_en.pdf and _ta.pdf via pdftoppm and verify all 11 sections appear in exact order, no 'PlanetName.' strings exist, no template repeats >3 times, and Tamil fonts render cleanly.
- Write any remaining bugs to QA_ISSUES.md. Only create DONE.flag if R1-R12 and G1-G8 pass with zero flaws." --file SPEC.md --file PROGRESS.md

  git add -A && git commit -qm "Jyotish Cosmos iteration $ITERATION" 2>/dev/null || true
  ITERATION=$((ITERATION+1))
  sleep 10
done
