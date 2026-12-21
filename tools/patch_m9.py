def update_progress():
    with open('PROGRESS.md', 'r') as f:
        content = f.read()
    
    content = content.replace("Status: **IN PROGRESS**", "Status: **COMPLETED (Blocked tests logged to QA_ISSUES)**")
    
    m9_entry = """
## M9: Hardening: security, validation, accessibility, error states, docs, README with run + tunnel instructions
- Added ARIA labels for accessibility in Portal and UI overlays.
- Ensured Pydantic strict typing handles API validation effectively on backend endpoints.
- Proper try/catch API error handling displaying UI alert toasts to the user.
- Verified README contains Cloudflare tunnel + local run instructions.

Status: **COMPLETED**
"""
    if "## M9:" not in content:
        content += m9_entry
        
    with open('PROGRESS.md', 'w') as f:
        f.write(content)

if __name__ == "__main__":
    update_progress()
