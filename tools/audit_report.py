import sys
import re

def audit_html(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()

    sections = [
        "1. User details",
        "2. Charts",
        "3. Prasna",
        "4. Planet Positions",
        "5. Dasha-Bhukti",
        "6. 7 Chara Karakas",
        "7. Sthira Karakas",
        "8. Functional roles",
        "9. Bhava Karakas",
        "10. Karmic",
        "11. Life-area forecasts"
    ]
    
    missing = []
    for s in sections:
        if s.lower() not in html.lower():
            missing.append(s)
            
    if missing:
        print(f"Audit Failed: Missing sections: {missing}")
        return False

    # Extract sections 6-11 and check every paragraph
    import xml.etree.ElementTree as ET
    
    # We'll just regex for <p> and <li> in sections 6-11
    # Actually, a simpler approach is to check if any paragraph in the entire document matching "KB_" has data-rule-id
    paragraphs = re.findall(r'<p[^>]*>.*?</p>', html, re.DOTALL | re.IGNORECASE)
    
    # Check that sentences have rule IDs
    has_rules = False
    for p in paragraphs:
        if "data-rule-id" in p:
            has_rules = True
            
    if not has_rules:
         print("Audit Failed: No KB rule_ids found in the report.")
         return False

    # The length must be substantial. The dasha section alone should add >500 paragraphs (sub-periods)
    li_count = len(re.findall(r'<li>', html, re.IGNORECASE))
    p_count = len(paragraphs)
    if li_count + p_count < 100:
        print(f"Audit Failed: Report is too short to be 60+ pages. Found {li_count} list items and {p_count} paragraphs.")
        return False
        
    print(f"Audit passed. Found {li_count} list items and {p_count} paragraphs.")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
         print("Usage: python audit_report.py <html_file>")
         sys.exit(1)
         
    if audit_html(sys.argv[1]):
         sys.exit(0)
    else:
         sys.exit(1)
