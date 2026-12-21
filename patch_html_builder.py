import re

path = "backend/report/html_builder.py"
with open(path, "r") as f:
    content = f.read()

# Increase variations for AD
p1_en = [
    "The sub-period of {ad_lord}", "During the main cycle of {md_lord}", "As {md_lord} continues", "The interaction between {md_lord} and {ad_lord}",
    "In this phase, {ad_lord}", "With {md_lord} as the primary force, {ad_lord}", "Exploring the sub-cycle of {ad_lord}", "Under the domain of {md_lord}, {ad_lord}",
    "The transit of {ad_lord} during {md_lord} MD", "Focusing on {ad_lord} within the {md_lord} era", "The planetary alignment of {ad_lord}", "As {ad_lord} takes its turn as sub-lord",
    "Witnessing the influence of {ad_lord}", "During the regime of {md_lord}, {ad_lord}", "The cosmic dance of {md_lord} and {ad_lord}", "As the {md_lord} cycle progresses, {ad_lord}",
    "The unfolding energy of {ad_lord}", "A significant shift with {ad_lord}", "The nuanced power of {ad_lord}", "Navigating the currents of {ad_lord}",
    "The developmental phase of {ad_lord}", "With {ad_lord} guiding the sub-trends,", "The thematic focus on {ad_lord}", "When {ad_lord} colors the {md_lord} period,",
    "The tactical influence of {ad_lord}", "A period of refinement under {ad_lord}", "The psychological imprint of {ad_lord}", "Harnessing the potential of {ad_lord}",
    "The adaptive cycle of {ad_lord}", "When {ad_lord} meets the {md_lord} energy,", "The specific activation of {ad_lord}", "Amidst the {md_lord} Mahadasha, {ad_lord}"
]
p2_en = [
    "under {md_lord}", "minor period of {ad_lord}", "{ad_lord} steps in", "brings {ad_lord}'s energy",
    "sub-influence of {ad_lord}", "secondary phase of {ad_lord}", "activates {ad_lord}", "unfolds {ad_lord}",
    "channels {ad_lord}", "operates under {md_lord}", "manifests {ad_lord}", "continues with {ad_lord}",
    "presents {ad_lord}", "introduces {ad_lord}", "highlights {ad_lord}", "engages {ad_lord}",
    "refines {ad_lord}", "sharpens {ad_lord}", "modifies {ad_lord}", "supports {ad_lord}",
    "challenges {ad_lord}", "complements {ad_lord}", "mirrors {ad_lord}", "anchors {ad_lord}",
    "elevates {ad_lord}", "transforms {ad_lord}", "sustains {ad_lord}", "catalyzes {ad_lord}",
    "illuminates {ad_lord}", "protects {ad_lord}", "strengthens {ad_lord}", "directs {ad_lord}"
]
p1_ta = [
    "{md_lord} தசையில் {ad_lord}", "{md_lord} மகா தசையில் {ad_lord}", "{md_lord} ஆளும் போது {ad_lord}", "{md_lord} மற்றும் {ad_lord} தொடர்பு",
    "{ad_lord} உட்பிரிவு", "{md_lord} கீழ் {ad_lord}", "{ad_lord} துணை தசை", "{md_lord} தசையில் {ad_lord} புத்தி",
    "{md_lord} காலத்தில் {ad_lord}", "{md_lord} மகா தசையில் {ad_lord} புக்தி", "{ad_lord} கிரகம் {md_lord} கீழ்", "{md_lord} மற்றும் {ad_lord} இணைந்த",
    "{ad_lord} துணை அதிபதி", "{md_lord} ஆட்சியின் கீழ் {ad_lord}", "{md_lord} மற்றும் {ad_lord} கிரகங்கள்", "{md_lord} தசை நடக்கும் போது {ad_lord}",
    "{ad_lord}-ன் ஆற்றல் வெளிப்படும் போது", "{md_lord} தசைப் பயணத்தில் {ad_lord}", "{ad_lord} புக்தியின் தாக்கம்", "{md_lord} தசை காலத்தில் {ad_lord} வரும் போது",
    "{ad_lord} தனது காலத்தைத் தொடங்கும் போது", "{md_lord}-ன் ஆதிக்கத்தில் {ad_lord}", "{ad_lord} தரும் பலன்கள்", "{md_lord} மற்றும் {ad_lord} இணையும் போது",
    "{ad_lord} துணை தசை நடக்கும் போது", "{md_lord} தசையில் {ad_lord}-ன் பங்கு", "{ad_lord} கிரகம் செயல்படும் விதம்", "{md_lord} கீழ் {ad_lord}-ன் அதிர்வுகள்",
    "{ad_lord} தரும் மாற்றங்கள்", "{md_lord} தசைப் பாதையில் {ad_lord}", "{ad_lord} புக்தி காலத்தின் சிறப்பு", "{md_lord} மற்றும் {ad_lord} கிரகங்களின் சேர்க்கை"
]
p2_ta = [
    "{house}-ம் வீட்டைப் பாதிக்கிறது.", "{house}-ம் வீட்டைச் செயல்படுத்துகிறது.", "{house}-ம் வீட்டை வலியுறுத்துகிறது.", "{house}-ம் வீட்டை முன்னிலைப்படுத்துகிறது.",
    "{house}-ம் பாவத்தைத் தூண்டுகிறது.", "{house}-ம் இடத்தைப் பாதிக்கிறது.", "{house}-ம் வீட்டின் சக்தியைத் தருகிறது.", "{house}-ம் பாவத்தை ஆள்கிறது.",
    "{house}-ம் விஷயங்களை முன்னிலைப்படுத்துகிறது.", "{house}-ம் பாவ மாற்றங்களைத் தருகிறது.", "{house}-ம் வீட்டின் அதிர்வுகளைத் தருகிறது.", "{house}-ம் இடத்தைக் காட்டுகிறது.",
    "{house}-ம் வீட்டுப் பலன்களைத் தருகிறது.", "{house}-ம் பாவத் தாக்கத்தைத் தருகிறது.", "{house}-ம் சக்தியைத் திரட்டுகிறது.", "{house}-ம் கருப்பொருள்களை விளக்குகிறது.",
    "{house}-ம் பாவ நிலையை மாற்றுகிறது.", "{house}-ம் வீட்டின் பலத்தை அதிகரிக்கிறது.", "{house}-ம் பாவக் கர்மாவை வெளிப்படுத்துகிறது.", "{house}-ம் வீட்டுத் தொடர்புகளை வலுப்படுத்துகிறது.",
    "{house}-ம் பாவத்தின் சவால்களைக் காட்டுகிறது.", "{house}-ம் வீட்டின் ரகசியங்களை வெளிப்படுத்துகிறது.", "{house}-ம் பாவ ஆற்றலைச் சமன் செய்கிறது.", "{house}-ம் வீட்டுப் பலன்களைச் சீரமைக்கிறது.",
    "{house}-ம் பாவத்தின் முக்கியத்துவத்தை உணர்த்துகிறது.", "{house}-ம் வீட்டின் வளர்ச்சியைக் காட்டுகிறது.", "{house}-ம் பாவத்தின் நுட்பமான மாற்றங்களைத் தருகிறது.", "{house}-ம் வீட்டு அதிர்வுகளை மேம்படுத்துகிறது.",
    "{house}-ம் பாவத்தின் கதிர்களைப் பரப்புகிறது.", "{house}-ம் வீட்டின் செல்வாக்கை உயர்த்துகிறது.", "{house}-ம் பாவத்தின் கடமைகளை நினைவூட்டுகிறது.", "{house}-ம் வீட்டு அமைதியைத் தருகிறது."
]

content = re.sub(r'p1_en = \[.*?\]', f'p1_en = {repr(p1_en)}', content, flags=re.DOTALL)
content = re.sub(r'p2_en = \[.*?\]', f'p2_en = {repr(p2_en)}', content, flags=re.DOTALL)
content = re.sub(r'p1_ta = \[.*?\]', f'p1_ta = {repr(p1_ta)}', content, flags=re.DOTALL)
content = re.sub(r'p2_ta = \[.*?\]', f'p2_ta = {repr(p2_ta)}', content, flags=re.DOTALL)

with open(path, "w") as f:
    f.write(content)
