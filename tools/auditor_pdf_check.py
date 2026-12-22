import fitz
import re
import collections

def check_pdf(path, is_tamil=False):
    print(f"Checking {path}...")
    doc = fitz.open(path)
    
    sections_found = []
    planetname_count = 0
    null_count = 0
    
    # regex for sections
    section_pattern = re.compile(r'(?i)^(?:Section\s+)?(\d+)\.?\s+(User details|Charts|Prasna|Planet Positions|Dasha|Chara Karakas|Sthira Karakas|Functional roles|Bhava Karakas|Karmic|Life-area)')
    
    text_content = ""
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text()
        text_content += text + "\n"
        
        # Check for 'PlanetName.'
        if 'PlanetName.' in text:
            planetname_count += text.count('PlanetName.')
            
        # Check for NULL chars or replacement chars
        null_count += text.count('\x00') + text.count('\uFFFD')
        
    print(f"Total pages: {len(doc)}")
    print(f"PlanetName strings found: {planetname_count}")
    print(f"NULL/Replacement chars found: {null_count}")

    # Check sections
    # Wait, the exact section names might differ slightly, let's just do a rough check or look at the text
    # Actually, let's look at the first few occurrences of section headers
    # The requirement is "all 11 sections appear in exact order"
    sections = [
        "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "10.", "11."
    ]
    
    # Template repeat check
    # Let's count common sentences
    sentences = [s.strip() for s in text_content.split('.') if len(s.strip()) > 30]
    # mask out planet names and numbers to find templates
    masked_sentences = []
    for s in sentences:
        s = re.sub(r'\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)\b', 'PLANET_TOKEN', s, flags=re.IGNORECASE)
        s = re.sub(r'\b\d+\b', 'NUMBER', s)
        masked_sentences.append(s)
        
    counts = collections.Counter(masked_sentences)
    repeats = {k: v for k, v in counts.items() if v > 3}
    
    print(f"Templates repeated > 3 times: {len(repeats)}")
    if len(repeats) > 0:
        for k, v in list(repeats.items())[:5]:
            print(f" - {v} times: {k[:100]}...")
            
    print("="*40)

check_pdf('reports/real_sreegeethesh_en.pdf', is_tamil=False)
check_pdf('reports/real_sreegeethesh_ta.pdf', is_tamil=True)
