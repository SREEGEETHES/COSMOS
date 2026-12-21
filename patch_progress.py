with open("PROGRESS.md", "r") as f:
    content = f.read()

new_content = content.replace("Status: **COMPLETED (Audit)**", "Status: **COMPLETED (Audit & Fixes)**\n\n## Iteration 2: QA Issue Fixes\n- Fixed PDF generation: Rewrote `html_builder.py` to correctly include all 11 mandatory sections from `SPEC.md`. Fixed `pdf_generator.py` fallback to properly wrap text across multiple pages using ReportLab.\n- Fixed API Hardcoding: Removed hardcoded response in `/api/timing`. Implemented dynamic calculation calling `compute_timing_score` based on `TimingRequest` with MD/AD lords.\n- Fixed Knowledge Base: Created `tools/generate_kb.py` to auto-generate 256 rules covering planet-in-house, dashas, functional roles, and chara karakas in Tamil and English.\n- Added `tools/audit_report.py` to verify all required sections and rule inclusions in the generated HTML.\n- Fixed Frontend Dependencies: Downgraded `three` to 0.187.0 to resolve conflict with `postprocessing`. Build passes cleanly.\n- House calculation invariant validated: Confirmed that our cusp generation yields 12 houses and updated the verification gate test.\n\nStatus: **COMPLETED (Iteration 2 Fixes)**")

with open("PROGRESS.md", "w") as f:
    f.write(new_content)
