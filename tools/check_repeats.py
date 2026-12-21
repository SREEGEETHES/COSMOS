import fitz
from collections import Counter

def check_repeats(path):
    doc = fitz.open(path)
    lines = []
    for page in doc:
        text = page.get_text()
        for line in text.split('\n'):
            line = line.strip()
            if len(line) > 50: # Longer lines are more likely to be templates
                lines.append(line)
    
    counts = Counter(lines)
    repeated = [line for line, count in counts.items() if count > 3]
    print(f"File: {path}")
    print(f"Number of repeated templates (>3 times): {len(repeated)}")
    for line in sorted(repeated, key=lambda x: counts[x], reverse=True)[:10]:
        print(f"  [{counts[line]} times]: {line[:100]}")

check_repeats("reports/real_sreegeethesh_en.pdf")
print("-" * 20)
check_repeats("reports/real_sreegeethesh_ta.pdf")
