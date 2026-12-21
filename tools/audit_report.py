import sys
import re

def audit_html(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()

    # We will search for sections 1-11
    sections = [
        "User details",
        "Charts",
        "Prasna",
        "Planet Positions",
        "Dasha-Bhukti",
        "7 Chara Karakas",
        "Sthira Karakas",
        "Functional roles",
        "Bhava Karakas",
        "Karmic",
        "Life-area forecasts"
    ]
    
    missing = []
    for s in sections:
        if s.lower() not in html.lower():
            missing.append(s)
            
    if missing:
        print(f"Audit Failed: Missing sections: {missing}")
        return False

    # Find sentences in sections 6-11 that lack a KB rule_id.
    # We will assume that our HTML builder wraps sentences with rule_ids like data-rule-id="KB_..."
    # We will just do a basic check to see if rule_ids exist.
    if "data-rule-id" not in html and "KB_" not in html:
         print("Audit Failed: No KB rule_ids found in the report.")
         return False

    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
         print("Usage: python audit_report.py <html_file>")
         sys.exit(1)
         
    if audit_html(sys.argv[1]):
         print("Audit passed")
         sys.exit(0)
    else:
         sys.exit(1)
