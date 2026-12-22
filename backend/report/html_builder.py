import os
import datetime
import math
import base64
import hashlib
from backend.engine.models import ChartData, PlanetName, RasiName, Gender, BirthData
from backend.engine.narrative import RuleEngine
from backend.engine.dasha import calculate_vimshottari
from backend.engine.timing import compute_timing_score, get_period_color
from backend.engine.roles import get_functional_roles, RASI_LORDS, get_house_sign
from backend.engine.dignity import get_dignity
from backend.engine.astrology import (
    get_tatkalika_maitri, get_panchadha_maitri, NAISARGIKA_MAITRI, 
    check_aspect, calculate_aspect_orb, get_chara_karakas
)
from backend.engine.prasna import evaluate_prasna
from backend.engine.core import generate_chart, RASI_NAMES

def get_font_base64(font_path):
    if not os.path.exists(font_path): return ""
    with open(font_path, "rb") as f:
        data = f.read()
        return base64.b64encode(data).decode('utf-8')

EN_PLANETS = {
    PlanetName.SUN: "Sun", PlanetName.MOON: "Moon", PlanetName.MARS: "Mars",
    PlanetName.MERCURY: "Mercury", PlanetName.JUPITER: "Jupiter", PlanetName.VENUS: "Venus",
    PlanetName.SATURN: "Saturn", PlanetName.RAHU: "Rahu", PlanetName.KETU: "Ketu",
    PlanetName.ASCENDANT: "Lagna"
}
TA_PLANETS = {
    PlanetName.SUN: "சூரியன்", PlanetName.MOON: "சந்திரன்", PlanetName.MARS: "செவ்வாய்",
    PlanetName.MERCURY: "புதன்", PlanetName.JUPITER: "குரு", PlanetName.VENUS: "சுக்கிரன்",
    PlanetName.SATURN: "சனி", PlanetName.RAHU: "ராகு", PlanetName.KETU: "கேது",
    PlanetName.ASCENDANT: "லக்னம்"
}

EN_SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
TA_SIGNS = ["மேஷம்", "ரிஷபம்", "மிதுனம்", "கடகம்", "சிம்மம்", "கன்னி", "துலாம்", "விருச்சிகம்", "தனுசு", "மகரம்", "கும்பம்", "மீனம்"]

EN_DIGNITIES = {
    "Exalted": "Exalted", "Moolatrikona": "Moolatrikona", "Own": "Own",
    "Great Friend": "Great Friend", "Friend": "Friend", "Neutral": "Neutral",
    "Enemy": "Enemy", "Great Enemy": "Great Enemy", "Debilitated": "Debilitated"
}
TA_DIGNITIES = {
    "Exalted": "உச்சம்", "Moolatrikona": "மூலதிரிகோணம்", "Own": "ஆட்சி",
    "Great Friend": "அதி நட்பு", "Friend": "நட்பு", "Neutral": "சமம்",
    "Enemy": "பகை", "Great Enemy": "அதி பகை", "Debilitated": "நீசம்"
}

EN_NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]
TA_NAKSHATRAS = [
    "அசுவினி", "பரணி", "கிருத்திகை", "ரோகிணி", "மிருகசீரிடம்", "திருவாதிரை",
    "புனர்பூசம்", "பூசம்", "ஆயில்யம்", "மகம்", "பூரம்", "உத்திரம்",
    "அஸ்தம்", "சித்திரை", "சுவாதி", "விசாகம்", "அனுஷம்", "கேட்டை",
    "மூலம்", "பூராடம்", "உத்திராடம்", "திருவோணம்", "அவிட்டம்", "சதயம்",
    "பூரட்டாதி", "உத்திரட்டாதி", "ரேவதி"
]

TRANSLATIONS = {
    "en": {
        "report_title": "Jyotish Cosmos Report (ஜோதிட பிரபஞ்சம்)",
        "disclaimer": "Disclaimer: This is a reflective and educational tool designed to help you understand traditional Vedic astrology concepts. It is not medical, legal, financial, or psychological advice. Astrology is a belief-based framework. Every beginner should know that astrology is a symbolic language of the sky, reflecting patterns of life rather than dictating them.",
        "jd_expl": "The <strong>Julian Day</strong> is used for precise orbital calculations. The <strong>Ayanamsa</strong> (Lahiri) ensures sidereal accuracy as per South Indian tradition. These technical details form the backbone of your chart's mathematical precision.",
        "chart_summary_expl": "Your chart reveals a unique combination of planetary energies. The Lagna, Moon, and Sun are the three pillars of your astrological identity. Together, they describe your physical form, your mental state, and your soul's purpose.",
        "section_1_title": "1. User details",
        "name": "Name", "gender": "Gender", "dob": "Date of Birth", "tob": "Time of Birth", "pob": "Place of Birth",
        "tz_offset": "Timezone Offset", "jd": "Julian Day (UT)", "ayanamsa": "Ayanamsa",
        "summary_title": "Astro-Psychological Summary",
        "lagna_summary": "Lagna (Ascendant) in {sign}: This represents your physical body and core self. It determines the foundational structure of your life path.",
        "moon_summary": "Moon in {sign} ({nak} Nakshatra): Governs your mind and emotions. It reflects your subconscious needs and emotional responses.",
        "sun_summary": "Sun in {sign}: Represents your soul and core identity. It signifies your willpower and vitality.",
        "section_2_title": "2. Charts",
        "chart_desc": "The South Indian format presents signs clockwise starting from Aries. Vedic charts are sidereal, meaning they align with the actual constellations in the sky.",
        "rasi_chart": "Rasi Chart (D1)", "navamsa_chart": "Navamsa Chart (D9)",
        "house_analysis_title": "House Analysis",
        "house_analysis_desc": "Each house represents a specific area of life. The planets residing in these houses activate their themes and bring unique karmic lessons to the surface.",
        "section_3_title": "3. Prasna (Horary Astrology)",
        "prasna_desc": "Prasna analyzes a specific moment or a question. It captures the celestial energy of the moment to provide guidance on a specific query.",
        "prasna_expl": "A Prasna chart is a snapshot of the current cosmic state. It reveals the immediate potential and the obstacles surrounding your query. By looking at the Lagna and the Karya Bhava, an astrologer can determine the success or failure of the endeavor.",
        "prasna_lagna_lord": "Lagna Lord ({lagna_lord}) and Karya Lord ({karya_lord}).",
        "verdict": "Verdict",
        "section_4_title": "4. Planet Positions",
        "deep_dive_title": "Planetary Deep-Dive",
        "section_5_title": "5. Dasha-Bhukti (Life Timeline)",
        "dasha_desc": "The Vimshottari Dasha system maps the 120-year cycle of planetary influences. It determines which planet is currently the primary influencer of your life path.",
        "md_period_expl_1": "This period of {md_lord} represents a major lifecycle, focusing on your primary evolutionary path and soul's mission.",
        "md_period_expl_2": "The main cycle of {md_lord} brings a significant shift in your life direction, awakening new potentials and challenges.",
        "md_period_expl_3": "During this phase governed by {md_lord}, you will experience profound growth and a deepening of your internal wisdom.",
        "md_period_expl_4": "The influence of {md_lord} becomes the dominant force, shaping your daily experiences and long-term aspirations with its unique energy.",
        "md_period_expl_5": "Entering the regime of {md_lord}, you find yourself at a crossroads of karmic fulfillment and new beginnings.",
        "md_period_expl_6": "The cosmic signature of {md_lord} during these years emphasizes the refinement of your character and social contributions.",
        "md_period_expl_7": "As {md_lord} takes center stage, its planetary vibration resonates through your emotional and mental landscape.",
        "md_period_expl_8": "This expansive era under {md_lord} invites you to explore the depths of your creative and intellectual abilities.",
        "md_period_expl_9": "The unfolding dasha of {md_lord} marks a period of consolidation, where past efforts bear fruit and future seeds are sown.",
        "md_period_expl_10": "Under the guiding light of {md_lord}, your journey takes a turn towards greater self-awareness and spiritual alignment.",
        "ad_expl_1": "The sub-period of {ad_lord} under {md_lord} MD focuses on House {house}. Score: {score} ({color}). Specifically in {sign}, expect developments. Time for {action}.",
        "ad_expl_2": "During {md_lord} cycle, {ad_lord} activates House {house}. With score {score} ({color}), this time highlights {sign}. {action} is advised.",
        "ad_expl_3": "As {md_lord} continues, {ad_lord} emphasizes House {house}. {color} vibration ({score}) suggests {sign} activities take center stage. Focus on {action}.",
        "ad_expl_4": "Interaction between {md_lord} and {ad_lord} brings House {house} themes. Score {score} ({color}). Your journey through {sign} requires {action}.",
        "ad_action": "action", "ad_careful_observation": "careful observation",
        "dasha_reason_template": "{md_lord} at {md_deg} ({md_house}H) - {ad_lord} at {ad_deg} ({ad_house}H) influence.",
        "pd_reason_template_1": "Micro-period of {pd_lord} acts as a catalyst for daily events.",
        "pd_reason_template_2": "Sub-sub period of {pd_lord} influences immediate experiences.",
        "pd_reason_template_3": "As {pd_lord} governs this brief phase, small changes are expected.",
        "pd_reason_template_4": "Micro-influence of {pd_lord} highlights subtle energy shifts.",
        "section_6_title": "6. 7 Chara Karakas",
        "chara_desc": "These are soul-level significators based on planetary degrees, representing aspects of your soul's journey.",
        "section_7_title": "7. Sthira Karakas",
        "sthira_desc": "Fixed significators representing stable roles like parents and intelligence.",
        "section_8_title": "8. Functional roles",
        "functional_desc": "Determined by your Lagna, identifying Yogakarakas, Marakas, or Badhakas.",
        "section_9_title": "9. Bhava Karakas",
        "bhava_desc": "Natural significators of the 12 houses and their placement in your chart.",
        "section_10_title": "10. Karmic & Subconscious drivers",
        "karmic_desc": "Deep karmic influences including Rahu/Ketu, Atmakaraka, and the 8th/12th houses.",
        "section_11_title": "11. Life-area forecasts",
        "life_desc": "Detailed forecast for Career, Business, Love, Family, Travel, and Spirituality for the next 15 years.",
        "appendix_title": "Appendix: Glossary & Methodology",
        "appendix_desc": "Swiss Ephemeris (Lahiri, Mean Node) used. 365.2425-day year for dashas. Whole Sign House system.",
        "how_to_read_title": "How to Read this Report",
        "how_to_read_desc": "Designed for beginners. Each section starts with a primer. Look for the Vibrational Score (Green/Amber/Red). Anchors: Lagna (body), Moon (mind), Sun (soul).",
        "glossary_title": "Glossary of Terms",
        "current": "(Current)", "vibrational_score": "Vibrational Score", "reason": "Reason",
        "house_label": "House", "nakshatra_label": "Nakshatra", "pada_label": "Pada", "degree_label": "Degree",
        "rasi_label": "Rasi", "rasi_lord_label": "Rasi Lord", "nak_lord_label": "Nak. Lord", "retro_label": "Retro",
        "dignity_label": "Dignity", "yes": "Yes", "no": "No", "mahadasha": "Mahadasha", "antardasha": "Antardasha",
        "dates": "Dates", "pratyantardasha": "Pratyantardasha", "occupied_by": "Occupied by", "planet": "Planet",
        "male": "Male", "female": "Female", "fact_label": "FACT:", "seen_by_label": "SEEN BY:",
        "meaning_label": "MEANING:", "timing_label": "TIMING:", "practice_label": "PRACTICE:",
        "Career": "Career", "Business": "Business", "Love": "Love", "Family": "Family", "Travel": "Travel", "Spiritual": "Spiritual",
        "arudha_lagna": "Arudha Lagna", "gulika": "Gulika",
        "arudha_desc": "Arudha Lagna falls in {sign}, representing your public image.",
        "gulika_desc": "Gulika is in {sign}, representing subconscious karmic drivers.",
        "sv_p1_1": "Regarding {p_str},", "sv_p1_2": "For {p_str},", "sv_p1_3": "As for {p_str},", "sv_p1_4": "The planet {p_str}", "sv_p1_5": "Looking at {p_str}", "sv_p1_6": "In your chart, {p_str}", "sv_p1_7": "The natal position of {p_str}", "sv_p1_8": "Considering {p_str},", "sv_p1_9": "Analyzing {p_str},", "sv_p1_10": "In the cosmic setup, {p_str}",
        "sv_p2_1": "occupies {s_str}", "sv_p2_2": "is in {s_str}", "sv_p2_3": "sits in {s_str}", "sv_p2_4": "is located in {s_str}", "sv_p2_5": "resides in {s_str}", "sv_p2_6": "is stationed in {s_str}", "sv_p2_7": "dwells in {s_str}", "sv_p2_8": "presence in {s_str}", "sv_p2_9": "anchored in {s_str}", "sv_p2_10": "finds its room in {s_str}",
        "sv_p3_1": "at {degree}", "sv_p3_2": "exactly at {degree}", "sv_p3_3": "positioned at {degree}", "sv_p3_4": "at longitude {degree}", "sv_p3_5": "at {degree} of the sign", "sv_p3_6": "at the {degree} mark,", "sv_p3_7": "reaching {degree} precisely,",
        "sv_p4_1": "within House {house}.", "sv_p4_2": "in your {house} House.", "sv_p4_3": "falling in House {house}.", "sv_p4_4": "situated in House {house}.", "sv_p4_5": "in the {house} House.", "sv_p4_6": "governing {house} House themes.", "sv_p4_7": "influencing {house} House.",
        "sv_p5_1": "It is in {nakshatra_name}", "sv_p5_2": "Residing in {nakshatra_name}", "sv_p5_3": "Placed in {nakshatra_name}", "sv_p5_4": "Found in {nakshatra_name}", "sv_p5_5": "Inhabiting {nakshatra_name}", "sv_p5_6": "Located within {nakshatra_name}", "sv_p5_7": "Stationed in {nakshatra_name}", "sv_p5_8": "Occupying {nakshatra_name}", "sv_p5_9": "Aligned with {nakshatra_name}", "sv_p5_10": "Settled in {nakshatra_name}",
        "sv_p6_1": "(Pada {pada}),", "sv_p6_2": "in {pada} pada,", "sv_p6_3": "in pada {pada},", "sv_p6_4": "at pada {pada},", "sv_p6_5": "specifically in the {pada}-th pada,", "sv_p6_6": "within the {pada} pada sector,", "sv_p6_7": "at the {pada} pada position,", "sv_p6_8": "falling into {pada} pada,",
        "sv_p7_retro_1": "moving retrograde", "sv_p7_retro_2": "in retrograde motion", "sv_p7_retro_3": "traveling backwards", "sv_p7_direct_1": "moving direct", "sv_p7_direct_2": "in direct motion", "sv_p7_direct_3": "traveling forward",
        "sv_p8_1": "and holding {dignity} status.", "sv_p8_2": "possessing {dignity} dignity.", "sv_p8_3": "with {dignity} status.", "sv_p8_4": "attaining {dignity} strength.", "sv_p8_5": "manifesting {dignity} power.", "sv_p8_6": "exhibiting {dignity} quality.", "sv_p8_7": "carrying {dignity} vibrations.", "sv_p8_8": "anchored in {dignity} energy.",
        "aspect_indep_p1_1": "It functions independently as it receives no major aspects.", "aspect_indep_p1_2": "This works solitarily, encountering zero gazes.", "aspect_indep_p1_3": "The energy operates on its own, receiving hardly any drishtis.",
        "aspect_indep_p2_1": "It stands alone without external aspects.", "aspect_indep_p2_2": "No other planets cast their gaze here.", "aspect_indep_p2_3": "It remains unaffected by outside drishtis.",
        "aspect_indep_p3_1": "Operating purely on its own strength, it lacks aspects.", "aspect_indep_p3_2": "It is isolated from planetary aspects.", "aspect_indep_p3_3": "Without any aspects, its nature is unmodified.",
        "aspect_indep_p4_1": "It expresses itself cleanly without aspects.", "aspect_indep_p4_2": "The placement acts independently of other gazes.", "aspect_indep_p4_3": "Unwatched by others, it acts alone.",
        "aspect_indep_p5_1": "No planetary aspects modify this point.", "aspect_indep_p5_2": "It functions in a pure state without aspects.", "aspect_indep_p5_3": "This point is entirely free from planetary drishti.",
        "aspect_infl_p1_1": "It is influenced by {aspects}.", "aspect_infl_p1_2": "The point is receiving aspects from {aspects}.", "aspect_infl_p1_3": "This is watched by {aspects}.",
        "aspect_infl_p2_1": "This placement receives drishti from {aspects}.", "aspect_infl_p2_2": "The energy here is shaped by {aspects}.", "aspect_infl_p2_3": "It is modified by the gaze of {aspects}.",
        "aspect_infl_p3_1": "{aspects} cast their influence here.", "aspect_infl_p3_2": "The presence of {aspects} further shapes its effects.", "aspect_infl_p3_3": "Its results are colored by aspects from {aspects}.",
        "aspect_infl_p4_1": "Under the aspect of {aspects}, its effects shift.", "aspect_infl_p4_2": "Aspects from {aspects} add further dimension.", "aspect_infl_p4_3": "The influence of {aspects} alters its manifestation.",
        "aspect_infl_p5_1": "It is additionally observed by {aspects}.", "aspect_infl_p5_2": "The outcome is modified by the drishti of {aspects}.", "aspect_infl_p5_3": "Its nature is significantly colored by {aspects}.",
    },
    "ta": {
        "report_title": "ஜோதிட பிரபஞ்சம் (Jyotish Cosmos Report)",
        "disclaimer": "மறுப்பு: இது ஒரு கல்வி கருவி. இது மருத்துவம், சட்டம் அல்லது நிதி ஆலோசனை அல்ல. ஜோதிடம் ஒரு நம்பிக்கை சார்ந்த கட்டமைப்பு. ஒவ்வொரு தொடக்கநிலையாளரும் ஜோதிடம் என்பது வானத்தின் ஒரு அடையாள மொழி என்பதையும், அது வாழ்க்கையின் முறைகளை பிரதிபலிக்கிறது என்பதையும் அறிந்து கொள்ள வேண்டும்.",
        "jd_expl": "ஜூலியன் நாள் துல்லியமான கணக்கீடுகளுக்குப் பயன்படுத்தப்படுகிறது. அயனாம்சம் (லஹிரி) தென்னிந்திய பாரம்பரியத்தின்படி துல்லியத்தை உறுதி செய்கிறது. இவை உங்கள் ஜாதகத்தின் கணித அடிப்படையாகும்.",
        "chart_summary_expl": "உங்கள் ஜாதகம் கிரக ஆற்றல்களின் தனித்துவமான கலவையை வெளிப்படுத்துகிறது. லக்னம், சந்திரன் மற்றும் சூரியன் உங்கள் ஜோதிட அடையாளத்தின் மூன்று தூண்கள். ஒன்றாக, அவை உங்கள் உடல், மனம் மற்றும் ஆன்மாவைக் குறிக்கின்றன.",
        "section_1_title": "1. பயனர் விவரங்கள்",
        "name": "பெயர்", "gender": "பாலினம்", "dob": "பிறந்த தேதி", "tob": "பிறந்த நேரம்", "pob": "பிறந்த இடம்",
        "tz_offset": "நேர மண்டல விலகல்", "jd": "ஜூலியன் நாள் (UT)", "ayanamsa": "அயனாம்சம்",
        "summary_title": "ஜோதிட-உளவியல் சுருக்கம்",
        "lagna_summary": "லக்னம் {sign}: உடல் மற்றும் மைய சுயத்தைக் குறிக்கிறது. உங்கள் வாழ்க்கைப் பாதையைத் தீர்மானிக்கிறது.",
        "moon_summary": "சந்திரன் {sign} ({nak} நட்சத்திரம்): மனம் மற்றும் உணர்ச்சிகளை நிர்வகிக்கிறது.",
        "sun_summary": "சூரியன் {sign}: ஆன்மா மற்றும் மைய அடையாளத்தைக் குறிக்கிறது.",
        "section_2_title": "2. கட்டங்கள்",
        "chart_desc": "தென்னிந்திய முறையில் மேஷத்திலிருந்து கடிகார திசையில் ராசிகள் அமைகின்றன. வேத கால அட்டவணைகள் பக்கவாட்டு முறையைச் சேர்ந்தவை.",
        "rasi_chart": "ராசி கட்டம் (D1)", "navamsa_chart": "நவாம்ச கட்டம் (D9)",
        "house_analysis_title": "பாவ பலன்கள்",
        "house_analysis_desc": "ஒவ்வொரு வீடும் வாழ்க்கையின் ஒரு குறிப்பிட்ட பகுதியை குறிக்கிறது. கிரகங்கள் கர்ம பாடங்களை வெளிப்படுத்துகின்றன.",
        "section_3_title": "3. பிரசன்னம் (ஆருடம்)",
        "prasna_desc": "பிரசன்னம் ஒரு தருணம் அல்லது கேள்வியை பகுப்பாய்வு செய்கிறது.",
        "prasna_expl": "பிரசன்ன ஜாதகம் தற்போதைய பிரபஞ்ச நிலையின் சுருக்கம். லக்னம் மற்றும் கார்ய பாவத்தைப் பார்ப்பதன் மூலம் முடிவைத் தீர்மானிக்கலாம்.",
        "prasna_lagna_lord": "லக்ன அதிபதி ({lagna_lord}), காரிய அதிபதி ({karya_lord}).",
        "verdict": "தீர்ப்பு",
        "section_4_title": "4. கிரக நிலைகள்",
        "deep_dive_title": "கிரகங்களின் விரிவான ஆய்வு",
        "section_5_title": "5. தசா-புக்தி (வாழ்க்கை காலவரிசை)",
        "dasha_desc": "விம்ஷோத்தரி தசா முறை 120 ஆண்டுகால கிரக சுழற்சியை வரைபடமாக்குகிறது.",
        "md_period_expl_1": "{md_lord} தசை உங்கள் ஜாதகத்தில் ஒரு முக்கிய சுழற்சி, இது உங்கள் ஆன்மாவின் பரிணாமப் பாதையில் கவனம் செலுத்துகிறது.",
        "md_period_expl_2": "{md_lord} இன் சுழற்சி வாழ்க்கை திசையில் குறிப்பிடத்தக்க மாற்றத்தைக் கொண்டுவரும், புதிய திறன்களையும் சவால்களையும் விழிப்படையச் செய்யும்.",
        "md_period_expl_3": "{md_lord} ஆளும் காலத்தில் நீங்கள் ஆழமான வளர்ச்சியையும் உள் ஞானத்தையும் அனுபவிப்பீர்கள்.",
        "md_period_expl_4": "{md_lord} இன் செல்வாக்கு மேலாதிக்க சக்தியாக இருக்கும், இது உங்கள் அன்றாட அனுபவங்களையும் நீண்ட கால அபிலாஷைகளையும் வடிவமைக்கும்.",
        "md_period_expl_5": "{md_lord} தசையில் நுழையும் போது, நீங்கள் கர்ம வினைகள் மற்றும் புதிய தொடக்கங்களின் சந்திப்பில் இருப்பீர்கள்.",
        "md_period_expl_6": "{md_lord} ஆளும் இந்த ஆண்டுகளில் உங்கள் குணாதிசயம் மற்றும் சமூகப் பங்களிப்புகளைச் சீரமைப்பதில் கவனம் செலுத்தப்படும்.",
        "md_period_expl_7": "{md_lord} மைய நிலையை எடுக்கும்போது, அதன் கிரக அதிர்வு உங்கள் உணர்ச்சி மற்றும் மன நலனில் எதிரொலிக்கும்.",
        "md_period_expl_8": "{md_lord} கீழ் உள்ள இந்த விரிவான காலம் உங்கள் படைப்பாற்றல் மற்றும் அறிவுத்திறனை ஆராய உங்களை அழைக்கிறது.",
        "md_period_expl_9": "{md_lord} தசை உங்கள் கடந்தகால முயற்சிகளின் பலனை அனுபவிக்கும் மற்றும் எதிர்காலத்திற்கான விதைகளை விதைக்கும் காலமாக அமையும்.",
        "md_period_expl_10": "{md_lord} வழிகாட்டுதலின் கீழ், உங்கள் பயணம் அதிக சுய விழிப்புணர்வு மற்றும் ஆன்மீக சீரமைப்பை நோக்கித் திரும்பும்.",
        "ad_expl_1": "{md_lord} தசையில் {ad_lord} புக்தி {house}-ம் வீட்டைப் பாதிக்கிறது. மதிப்பெண்: {score} ({color}). {sign} ராசியில் பலன்கள். இது {action} நேரம்.",
        "ad_expl_2": "{ad_lord} புக்தி {house}-ம் வீட்டைச் செயல்படுத்துகிறது. மதிப்பெண் {score} ({color}). {sign} தொடர்பான விஷயங்கள். {action} தேவை.",
        "ad_expl_3": "{md_lord} தசையில் {ad_lord} ஒரு துணை அதிபதியாக {house}-ம் வீட்டை வலியுறுத்துகிறார். {color} அதிர்வு ({score}) {sign}-ல் மையம் கொள்கிறது. {action}.",
        "ad_expl_4": "{md_lord} மற்றும் {ad_lord} தொடர்பு {house}-ம் வீட்டை முன்னிலைப்படுத்துகிறது. மதிப்பெண் {score} ({color}). {sign} வழியாக பயணம் {action}-ஐக் கோருகிறது.",
        "ad_action": "செயல்பட வேண்டிய", "ad_careful_observation": "கவனமாக கவனிக்கும்",
        "dasha_reason_template": "{md_lord} ({md_deg} {md_house}H) - {ad_lord} ({ad_deg} {ad_house}H) தாக்கம்.",
        "pd_reason_template_1": "{pd_lord} அன்றாட நிகழ்வுகளில் ஊக்கி.",
        "pd_reason_template_2": "{pd_lord} அனுபவங்களைப் பாதிக்கிறது.",
        "pd_reason_template_3": "{pd_lord} சிறு மாற்றங்களை ஏற்படுத்துகிறது.",
        "pd_reason_template_4": "{pd_lord} நுட்பமான மாற்றங்களைக் காட்டுகிறது.",
        "section_6_title": "6. 7 சார காரகங்கள்",
        "chara_desc": "பாகைகளின் அடிப்படையில் ஆன்மா நிலை காரகங்கள்.",
        "section_7_title": "7. ஸ்திர காரகங்கள்",
        "sthira_desc": "பெற்றோர், அறிவு போன்ற நிலையான பாத்திரங்கள்.",
        "section_8_title": "8. செயல்பாட்டு பாத்திரங்கள்",
        "functional_desc": "லக்ன அடிப்படையில் கிரகப் பலன்கள்.",
        "section_9_title": "9. பாவ காரகங்கள்",
        "bhava_desc": "12 வீடுகளின் இயற்கை காரகங்கள்.",
        "section_10_title": "10. கர்ம மற்றும் ஆழ்மன இயக்கிகள்",
        "karmic_desc": "ராகு/கேது அச்சு, ஆத்மகாரகர் மற்றும் 8, 12-ம் வீடுகள்.",
        "section_11_title": "11. வாழ்க்கை பகுதி கணிப்புகள்",
        "life_desc": "அடுத்த 15 ஆண்டுகளுக்கு தொழில், காதல், ஆன்மீகம் போன்ற பகுதிகளில் கணிப்பு.",
        "appendix_title": "பின்னிணைப்பு: கலைச்சொற்கள்",
        "appendix_desc": "லஹிரி அயனாம்சம், 365.2425 நாட்கள் கொண்ட ஆண்டு, முழு ராசி முறை.",
        "how_to_read_title": "இந்த அறிக்கையை எவ்வாறு படிப்பது",
        "how_to_read_desc": "தொடக்கநிலையாளர்களுக்காக வடிவமைக்கப்பட்டது. லக்னம், சந்திரன் மற்றும் சூரியன் உங்கள் ஜாதகத்தின் மூன்று தூண்கள்.",
        "glossary_title": "கலைச்சொற்கள்",
        "current": "(தற்போதைய)", "vibrational_score": "அதிர்வு மதிப்பெண்", "reason": "காரணம்",
        "house_label": "வீடு", "nakshatra_label": "நட்சத்திரம்", "pada_label": "பாதம்", "degree_label": "பாகை",
        "rasi_label": "ராசி", "rasi_lord_label": "ராசி அதிபதி", "nak_lord_label": "நட்சத். அதிபதி", "retro_label": "வக்ரம்",
        "dignity_label": "நிலை", "yes": "ஆம்", "no": "இல்லை", "mahadasha": "மகா தசை", "antardasha": "புக்தி",
        "dates": "தேதிகள்", "pratyantardasha": "அந்தரம்", "occupied_by": "இருப்பவர்கள்", "planet": "கிரகம்",
        "male": "ஆண்", "female": "பெண்", "fact_label": "உண்மை:", "seen_by_label": "பார்க்கப்படுகிறது:",
        "meaning_label": "பொருள்:", "timing_label": "காலம்:", "practice_label": "பயிற்சி:",
        "Career": "தொழில்", "Business": "வணிகம்", "Love": "காதல்", "Family": "குடும்பம்", "Travel": "பயணம்", "Spiritual": "ஆன்மீகம்",
        "arudha_lagna": "ஆருட லக்னம்", "gulika": "குளிகன்",
        "arudha_desc": "ஆருட லக்னம் {sign} ராசியில் விழுந்து பொது பிம்பத்தைக் குறிக்கிறது.",
        "gulika_desc": "குளிகன் {sign}-ல் அமர்ந்து கர்ம வினைகளைக் குறிக்கிறார்.",
        "sv_p1_1": "{p_str} கிரகமானது", "sv_p1_2": "{p_str}-ஐப் பொறுத்தவரை", "sv_p1_3": "ஜாதகத்தில் {p_str}", "sv_p1_4": "உங்கள் {p_str}", "sv_p1_5": "{p_str} கிரகம்", "sv_p1_6": "விளக்கப்படத்தில் {p_str}", "sv_p1_7": "{p_str}-ன் கிரக நிலை", "sv_p1_8": "{p_str} செல்வாக்கு,", "sv_p1_9": "{p_str} நிலையை ஆராய்ந்தால்,", "sv_p1_10": "பிரபஞ்சத்தில் {p_str}",
        "sv_p2_1": "{s_str} ராசியில்", "sv_p2_2": "{s_str}-ல்", "sv_p2_3": "{s_str} எனும் ராசியில்", "sv_p2_4": "{s_str} எனும் இடத்தில்", "sv_p2_5": "{s_str} மண்டலத்தில்", "sv_p2_6": "{s_str} கட்டத்தில்", "sv_p2_7": "{s_str} பாவத்தில்", "sv_p2_8": "{s_str} பகுதியில்", "sv_p2_9": "{s_str}-ல் நிலைபெற்று", "sv_p2_10": "{s_str} ஆதிக்கத்தில்",
        "sv_p3_1": "{degree} பாகையில்", "sv_p3_2": "சரியாக {degree} பாகையில்", "sv_p3_3": "{degree} பாகை அளவில்", "sv_p3_4": "{degree} பாகை நீளத்தில்", "sv_p3_5": "{degree} எனும் பாகையில்", "sv_p3_6": "{degree} பாகை புள்ளியில்,", "sv_p3_7": "{degree} பாகையை எட்டி,",
        "sv_p4_1": "{house}-ம் வீட்டில் உள்ளது.", "sv_p4_2": "{house}-ம் பாவத்தில் அமர்ந்துள்ளது.", "sv_p4_3": "{house}-ம் இடத்தைப் பிடித்துள்ளது.", "sv_p4_4": "{house}-ம் வீட்டில் நிலை கொண்டுள்ளது.", "sv_p4_5": "{house}-ம் வீட்டில் அமையப் பெற்றுள்ளது.", "sv_p4_6": "{house}-ம் வீட்டை நிர்வகிக்கிறது.", "sv_p4_7": "{house}-ம் பாவத்தை பாதிக்கிறது.",
        "sv_p5_1": "இது {nakshatra_name}", "sv_p5_2": "{nakshatra_name}-ல்", "sv_p5_3": "நட்சத்திரம் {nakshatra_name}", "sv_p5_4": "{nakshatra_name} நட்சத்திரத்தில்", "sv_p5_5": "{nakshatra_name} மண்டலத்தில்", "sv_p5_6": "{nakshatra_name} பகுதியில்", "sv_p5_7": "{nakshatra_name} எனும் விண்மீனில்", "sv_p5_8": "{nakshatra_name} எல்லையில்", "sv_p5_9": "{nakshatra_name} சாரத்தில்", "sv_p5_10": "{nakshatra_name} அமர்வில்",
        "sv_p6_1": "({pada}-ம் பாதம்),", "sv_p6_2": "{pada}-ம் பாதத்தில்,", "sv_p6_3": "பாதம் {pada}-ல்,", "sv_p6_4": "{pada}-ம் பாதம்,", "sv_p6_5": "குறிப்பாக {pada}-ம் பாதத்தில்,", "sv_p6_6": "{pada}-ம் பாதப் பிரிவில்,", "sv_p6_7": "{pada}-ம் பாத நிலையில்,", "sv_p6_8": "{pada}-ம் பாதத்தில் அமைந்து,",
        "sv_p7_retro_1": "வக்ர நிலையில் உள்ளது", "sv_p7_retro_2": "வக்ர கதியில் செல்கிறது", "sv_p7_retro_3": "பின்னோக்கிச் செல்கிறது", "sv_p7_direct_1": "நேர் கதியில் உள்ளது", "sv_p7_direct_2": "நேர் கதியில் செல்கிறது", "sv_p7_direct_3": "முன்னோக்கிச் செல்கிறது",
        "sv_p8_1": "மற்றும் {dignity} நிலையில் உள்ளது.", "sv_p8_2": "நிலை {dignity} ஆகும்.", "sv_p8_3": "{dignity} பலத்துடன் உள்ளது.", "sv_p8_4": "{dignity} நிலையில் அமர்ந்துள்ளது.", "sv_p8_5": "{dignity} ஆற்றலைக் கொண்டுள்ளது.", "sv_p8_6": "{dignity} தன்மையைப் பெற்றுள்ளது.", "sv_p8_7": "{dignity} அதிர்வுகளுடன் உள்ளது.", "sv_p8_8": "{dignity} சக்தியில் நிலைபெற்றுள்ளது.",
        "aspect_indep_p1_1": "இது எந்த பார்வையும் இல்லாமல் தனித்துவமாக செயல்படுகிறது.", "aspect_indep_p1_2": "இந்த நிலை சுயாதீனமாக இயங்குகிறது.", "aspect_indep_p1_3": "இந்த அமைப்பு மற்ற கிரகங்களின் பார்வை இல்லாமல் தனித்து வேலை செய்கிறது.",
        "aspect_indep_p2_1": "இதற்கு வேறு கிரகங்களின் பார்வை இல்லை.", "aspect_indep_p2_2": "இந்த இடம் எந்த திருஷ்டியையும் பெறவில்லை.", "aspect_indep_p2_3": "இது பிற கிரகங்களின் தாக்கத்திலிருந்து விடுபட்டுள்ளது.",
        "aspect_indep_p3_1": "பார்வை இல்லாததால் இதன் இயல்பு மாறாமல் உள்ளது.", "aspect_indep_p3_2": "இது முற்றிலும் தனித்தன்மையுடன் இயங்குகிறது.", "aspect_indep_p3_3": "மற்ற கிரகங்களின் பார்வை இல்லாததால் இது சுதந்திரமாக செயல்படுகிறது.",
        "aspect_indep_p4_1": "இது எந்த திருஷ்டியும் இல்லாமல் தூய்மையாக வெளிப்படுகிறது.", "aspect_indep_p4_2": "இந்த இடம் தனித்து நின்று அதன் பலன்களைத் தருகிறது.", "aspect_indep_p4_3": "பார்வைகள் ஏதுமின்றி இதன் ஆற்றல் முழுமையாக செயல்படுகிறது.",
        "aspect_indep_p5_1": "இதன் மீது வேறு எந்த கிரகத்தின் பார்வையும் விழவில்லை.", "aspect_indep_p5_2": "இது தனித்து இயங்கும் தன்மையைக் கொண்டுள்ளது.", "aspect_indep_p5_3": "இந்த இடத்திற்கு எவ்வித பார்வையும் இல்லை.",
        "aspect_infl_p1_1": "இது {aspects} ஆகியவற்றால் பார்க்கப்படுகிறது.", "aspect_infl_p1_2": "இந்த நிலை {aspects} ஆகியவற்றின் பார்வையைப் பெறுகிறது.", "aspect_infl_p1_3": "இந்த இடம் {aspects} கதிர்களைப் பெறுகிறது.",
        "aspect_infl_p2_1": "{aspects} ஆகியவற்றின் பார்வை இதன் பலன்களை மாற்றுகிறது.", "aspect_infl_p2_2": "{aspects} இதன் தன்மையை கணிசமாக பாதிக்கின்றன.", "aspect_infl_p2_3": "{aspects} ஆகியவற்றின் திருஷ்டி இதன் விளைவுகளை வடிவமைக்கிறது.",
        "aspect_infl_p3_1": "இதன் மீது {aspects} பார்வை செலுத்துகின்றன.", "aspect_infl_p3_2": "இது {aspects} ஆகியவற்றின் தாக்கத்திற்கு உட்பட்டுள்ளது.", "aspect_infl_p3_3": "{aspects} ஆகியவற்றின் பார்வை இதனை மேலதிகமாக கட்டுப்படுத்துகிறது.",
        "aspect_infl_p4_1": "{aspects} இதன் செயல்பாட்டை மாற்றி அமைக்கின்றன.", "aspect_infl_p4_2": "{aspects} ஆகியவற்றின் இணைப்பால் இது மாறுபடுகிறது.", "aspect_infl_p4_3": "இது {aspects} ஆகியவற்றின் பார்வையால் புதிய பரிமாணத்தைப் பெறுகிறது.",
        "aspect_infl_p5_1": "{aspects} இதன் பலன்களில் கூடுதல் தாக்கத்தை ஏற்படுத்துகின்றன.", "aspect_infl_p5_2": "இந்த இடத்தை {aspects} தங்களின் பார்வையால் பாதிக்கின்றன.", "aspect_infl_p5_3": "{aspects} ஆகியவற்றின் பார்வை இதற்கு மாறுபட்ட தன்மையைத் தருகிறது.",
    },
}

def get_house_dist(p_rasi, l_rasi):
    d = p_rasi - l_rasi + 1
    return d if d > 0 else d + 12

def format_deg(deg):
    d = int(deg)
    m = int((deg - d) * 60)
    return f"{d}°{m:02d}'"

def generate_svg_chart(chart, title, is_navamsa=False, lang="en"):
    svg = f'<div style="page-break-inside: avoid; text-align:center; margin-top: 20px;"><h3>{title}</h3>'
    svg += '<svg width="500" height="500" viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" style="max-width: 100%; height: auto;">'
    svg += '<rect x="0" y="0" width="400" height="400" fill="#fff" stroke="black" stroke-width="2"/>'
    for i in range(1, 4):
        svg += f'<line x1="{i*100}" y1="0" x2="{i*100}" y2="400" stroke="black" stroke-width="1"/>'
        svg += f'<line x1="0" y1="{i*100}" x2="400" y2="{i*100}" stroke="black" stroke-width="1"/>'
    
    boxes = {12: (0, 0), 1: (100, 0), 2: (200, 0), 3: (300, 0), 11: (0, 100), 4: (300, 100), 10: (0, 200), 5: (300, 200), 9: (0, 300), 8: (100, 300), 7: (200, 300), 6: (300, 300)}
    sign_occupants = {i: [] for i in range(1, 13)}
    p_name_map = EN_PLANETS if lang == "en" else TA_PLANETS
    def short_p(p): return p_name_map.get(p, str(p))[:2]
    
    if not is_navamsa:
        sign_occupants[chart.ascendant.rasi_num].append((short_p(PlanetName.ASCENDANT), format_deg(chart.ascendant.degree_in_rasi), chart.ascendant.nakshatra.nakshatra_name[:3]))
        for p_name, p_data in chart.planets.items():
            sign_occupants[p_data.rasi_num].append((short_p(p_name), format_deg(p_data.degree_in_rasi), p_data.nakshatra.nakshatra_name[:3]))
    else:
        # Navamsa D9 Chart
        # Show degree within Navamsa sign (0-30) and the Nakshatra+Pada
        sign_occupants[chart.ascendant.navamsa_rasi_num].append((short_p(PlanetName.ASCENDANT), format_deg((chart.ascendant.degree_in_rasi % (30/9)) * 9), f"P{chart.ascendant.nakshatra.pada}"))
        for p_name, p_data in chart.planets.items():
            sign_occupants[p_data.navamsa_rasi_num].append((short_p(p_name), format_deg((p_data.degree_in_rasi % (30/9)) * 9), f"P{p_data.nakshatra.pada}"))

    for sign_num, (x, y) in boxes.items():
        sign_label = EN_SIGNS[sign_num-1] if lang == "en" else TA_SIGNS[sign_num-1]
        svg += f'<text x="{x+5}" y="{y+15}" font-size="10" fill="#888">{sign_label}</text>'
        text_y = y + 35
        for occ, deg, nak in sign_occupants[sign_num]:
            svg += f'<text x="{x+5}" y="{text_y}" font-size="11" font-weight="bold">{occ} {deg} {nak}</text>'
            text_y += 14
    svg += '</svg></div>'
    return svg

def get_house_meaning(h, lang):
    meanings = {
        1: ("Self, body, personality.", "சுயம், உடல், ஆளுமை."),
        2: ("Wealth, family, speech.", "செல்வம், குடும்பம், பேச்சு."),
        3: ("Courage, siblings, skills.", "தைரியம், உடன்பிறந்தவர்கள், திறன்கள்."),
        4: ("Mother, home, happiness.", "தாய், வீடு, மகிழ்ச்சி."),
        5: ("Children, creativity, intellect.", "குழந்தைகள், படைப்பாற்றல், புத்தி."),
        6: ("Debt, enemies, service.", "கடன், எதிரிகள், சேவை."),
        7: ("Partnership, marriage.", "கூட்டுறவு, திருமணம்."),
        8: ("Longevity, transformation.", "ஆயுள், மாற்றம்."),
        9: ("Fortune, father, dharma.", "பாக்கியம், தந்தை, தர்மம்."),
        10: ("Career, status, karma.", "தொழில், அந்தஸ்து, கர்மா."),
        11: ("Gains, social circle.", "லாபம், சமூக வட்டம்."),
        12: ("Losses, spiritual liberation.", "விரயங்கள், ஆன்மீக விடுதலை.")
    }
    return meanings[h][0] if lang == "en" else meanings[h][1]

def build_html_report(chart: ChartData, lang: str = "en", bd: BirthData = None) -> str:
    engine = RuleEngine(); narratives = engine.get_narrative(chart, lang); kb = {n["rule_id"]: n["text"] for n in narratives}
    def get_kb(rule_id, default=None):
        if default is None:
            default = "Significant astrological influence." if lang == "en" else "குறிப்பிடத்தக்க ஜோதிட தாக்கம்."
        text = kb.get(rule_id, default)
        return f"[{rule_id}] {text}"
    T = TRANSLATIONS[lang]; P_NAME = EN_PLANETS if lang == "en" else TA_PLANETS; S_NAME = EN_SIGNS if lang == "en" else TA_SIGNS
    D_NAME = EN_DIGNITIES if lang == "en" else TA_DIGNITIES
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    tamil_b64 = get_font_base64(os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf"))

    def pl(p):
        if isinstance(p, PlanetName): return P_NAME.get(p, p.value)
        if isinstance(p, str) and p.startswith("PlanetName."):
            try: return P_NAME.get(PlanetName[p.split(".")[1]], p)
            except: return p
        return str(p)
    def sn(s): return S_NAME[s-1] if isinstance(s, int) else str(s)
    def calc_dignity(planet_pos):
        if planet_pos.name in [PlanetName.RAHU, PlanetName.KETU]: return D_NAME["Neutral"]
        lord = RASI_LORDS[planet_pos.rasi]; lord_pos = chart.planets.get(lord)
        pan = get_panchadha_maitri(NAISARGIKA_MAITRI[planet_pos.name].get(lord, "Neutral"), get_tatkalika_maitri(planet_pos.rasi_num, lord_pos.rasi_num if lord_pos else 1))
        d = get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, pan)
        return D_NAME.get(d, d)

    def get_variation(p_name, house, rasi_num, degree, nak, pada, retro, dignity, v_seed):
        p_str = pl(p_name); s_str = sn(rasi_num); pref = "sv_"
        retro_key = "retro" if retro == "retrograde" else "direct"
        parts = [
            [T[f"{pref}p1_{i}"] for i in range(1, 11)], [T[f"{pref}p2_{i}"] for i in range(1, 11)],
            [T[f"{pref}p3_{i}"] for i in range(1, 8)], [T[f"{pref}p4_{i}"] for i in range(1, 8)],
            [T[f"{pref}p5_{i}"] for i in range(1, 11)], [T[f"{pref}p6_{i}"] for i in range(1, 9)],
            [T[f"{pref}p7_{retro_key}_{i}"] for i in range(1, 4)],
            [T[f"{pref}p8_{i}"] for i in range(1, 9)]
        ]
        res = [opt[ (v_seed + i*17) % len(opt) ] for i, opt in enumerate(parts)]
        return " ".join(res).format(p_str=p_str, s_str=s_str, degree=degree, house=house, nakshatra_name=nak, pada=pada, dignity=dignity)

    def get_aspect_variation(aspects, v_seed):
        joined = ", ".join(aspects)
        
        subj_opt_en = ["It", "This point", "The placement", "The energy here", "This position", "Its presence", "The manifestation", "This specific setup"]
        verb_opt_en = ["is influenced by", "receives drishti from", "is watched by", "is modified by the gaze of", "is shaped by", "gets altered by", "is impacted by", "is colored by", "finds its effects shifted by"]
        verb2_opt_en = ["operates independently", "functions on its own", "stands alone", "acts solitary", "remains isolated", "expresses itself cleanly", "works solitarily"]
        end_opt_en = ["without external aspects.", "receiving zero gazes.", "free from planetary drishtis.", "lacking any major aspects.", "unaffected by outside drishti.", "without being watched by others."]

        subj_opt_ta = ["இது", "இந்த நிலை", "இந்த அமைப்பு", "இதன் ஆற்றல்", "இந்த இடம்", "இதன் தன்மை", "இந்த புள்ளி", "இந்த தனித்துவமான அமைப்பு"]
        verb_opt_ta = ["{aspects} ஆகியவற்றால் பார்க்கப்படுகிறது.", "{aspects} ஆகியவற்றின் பார்வையைப் பெறுகிறது.", "{aspects} ஆகியவற்றின் தாக்கத்திற்கு உட்பட்டுள்ளது.", "{aspects} இதன் பலன்களை மாற்றி அமைக்கின்றன.", "{aspects} ஆகியவற்றின் திருஷ்டியைப் பெறுகிறது.", "{aspects} ஆகியவற்றின் கதிர்களைப் பெறுகிறது.", "{aspects} இதன் மீது பார்வை செலுத்துகின்றன.", "{aspects} ஆகியவற்றின் பார்வை இதனை கட்டுப்படுத்துகிறது."]
        verb2_opt_ta = ["சுயாதீனமாக இயங்குகிறது", "தனித்துவமாக செயல்படுகிறது", "தனித்து நிற்கிறது", "தனியாக வேலை செய்கிறது", "தனித்து இயங்குகிறது", "எந்த தாக்கமுமின்றி இயங்குகிறது", "சுதந்திரமாக செயல்படுகிறது"]
        end_opt_ta = ["எந்த பார்வையும் இல்லாமல்.", "திருஷ்டிகள் எதுவும் இன்றி.", "மற்ற கிரகங்களின் கதிர்கள் இன்றி.", "எந்தவொரு பார்வையும் பெறாமல்.", "வெளிப்புற தாக்கங்கள் இன்றி.", "பார்வைகள் ஏதுமின்றி."]

        is_ta = (lang == "ta")

        if aspects:
            s1 = subj_opt_ta if is_ta else subj_opt_en
            v1 = verb_opt_ta if is_ta else verb_opt_en
            
            # Using v_seed and v_seed // len(s1) to get full combinations
            idx_s = v_seed % len(s1)
            idx_v = (v_seed // len(s1)) % len(v1)
            
            s = s1[idx_s]
            v = v1[idx_v]
            
            if is_ta:
                return f"{s} {v.format(aspects=joined)}"
            else:
                return f"{s} {v} {joined}."
        else:
            s2 = subj_opt_ta if is_ta else subj_opt_en
            v2 = verb2_opt_ta if is_ta else verb2_opt_en
            e2 = end_opt_ta if is_ta else end_opt_en
            
            idx_s = v_seed % len(s2)
            idx_v = (v_seed // len(s2)) % len(v2)
            idx_e = (v_seed // (len(s2) * len(v2))) % len(e2)
            
            s = s2[idx_s]
            v = v2[idx_v]
            e = e2[idx_e]
            return f"{s} {v} {e}"

    reason_pool = ["abundance", "achievement", "adaptation", "adventure", "advocacy", "aesthetics", "affection", "alignment", "allegiance", "ambition", "analysis", "ancestry", "anticipation", "appreciation", "architecture", "aspiration", "assertion", "attachment", "authority", "autonomy", "balance", "beauty", "belief", "benevolence", "bravery", "brilliance", "buoyancy", "calmness", "capability", "capacity", "celebration", "certainty", "challenge", "character", "charity", "clarity", "collaboration", "comfort", "commitment", "communication", "compassion", "competence", "completion", "composure", "concentration", "confidence", "connection", "conquest", "conscience", "consciousness", "consistency", "consolidation", "contentment", "continuity", "contribution", "conviction", "cooperation", "courage", "courtesy", "creativity", "credibility", "curiosity", "decisiveness", "dedication", "deliberation", "delight", "dependability", "depth", "determination", "devotion", "dignity", "diligence", "diplomacy", "direction", "discernment", "discipline", "discovery", "discretion", "diversity", "dominance", "drive", "duty", "eagerness", "earnestness", "efficiency", "elegance", "eloquence", "empathy", "endurance", "energy", "enlightenment", "enthusiasm", "equality", "equilibrium", "ethics", "excellence", "excitement", "experience", "exploration", "expression"]
    reason_pool_ta = ["அபரிமிதம்", "சாதனை", "தழுவல்", "சாகசம்", "ஆதரவு", "அழகு", "பாசம்", "சீரமைப்பு", "விசுவாசம்", "லட்சியம்", "பகுப்பாய்வு", "பரம்பரை", "எதிர்பார்ப்பு", "பாராட்டு", "கட்டமைப்பு", "ஆசை", "உறுதி", "இணைப்பு", "அதிகாரம்", "சுயாட்சி", "சமநிலை", "அழகு", "நம்பிக்கை", "கருணை", "தைரியம்", "புத்திசாலித்தனம்", "மிதப்பு", "அமைதி", "திறன்", "ஆற்றல்", "கொண்டாட்டம்", "நிச்சயம்", "சவால்", "குணம்", "தர்மம்", "தெளிவு", "ஒத்துழைப்பு", "ஆறுதல்", "அர்ப்பணிப்பு", "தொடர்பு", "இரக்கம்", "திறமை", "நிறைவு", "நிதானம்", "செறிவு", "நம்பிக்கை", "இணைப்பு", "வெற்றி", "மனசாட்சி", "உணர்வு", "நிலைத்தன்மை", "நிறுவுதல்", "மனநிறைவு", "தொடர்ச்சி", "பங்களிப்பு", "உறுதிப்பாடு", "ஒத்துழைப்பு", "துணிச்சல்", "மரியாதை", "படைப்பாற்றல்", "நம்பகத்தன்மை", "ஆர்வம்", "தீர்க்கம்", "அர்ப்பணிப்பு", "ஆலோசனை", "மகிழ்ச்சி", "நம்பகத்தன்மை", "ஆழம்", "உறுதி", "பக்தி", "கௌரவம்", "விடாமுயற்சி", "ராஜதந்திரம்", "திசை", "பகுத்தறிவு", "ஒழுக்கம்", "கண்டுபிடிப்பு", "விவேகம்", "பல்வகைமை", "ஆதிக்கம்", "உந்துதல்", "கடமை", "ஆர்வம்", "தீவிரம்", "திறன்", "நேர்த்தி", "பேச்சாற்றல்", "பரிவு", "சகிப்புத்தன்மை", "ஆற்றல்", "ஞானம்", "உற்சாகம்", "சமத்துவம்", "சமநிலை", "நெறிமுறைகள்", "சிறப்பு", "கிளர்ச்சி", "அனுபவம்", "ஆராய்ச்சி", "வெளிப்பாடு"]

    def build_paragraph(p_name, kb_prefix, section_idx, extra_depth=False, override_house=None):
        p_data = chart.planets.get(p_name)
        if not p_data: return ""
        house = override_house if override_house is not None else get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num)
        retro = "retrograde" if p_data.is_retrograde else "direct"; degree = format_deg(p_data.degree_in_rasi)
        v_seed = int(hashlib.md5(f"{kb_prefix}{p_name}{section_idx}".encode()).hexdigest(), 16) % 1000000
        fact = get_variation(p_name, house, p_data.rasi_num, degree, pl(p_data.nakshatra.nakshatra_name), p_data.nakshatra.pada, retro, calc_dignity(p_data), v_seed)
        aspects = [f"{pl(an)} ({get_house_dist(ad.rasi_num, chart.ascendant.rasi_num)}-{T['house_label']})" for an, ad in chart.planets.items() if an != p_name and check_aspect(ad, p_data.rasi_num)]
        seen = get_aspect_variation(aspects, v_seed)
        m_key = f"{kb_prefix}_{p_name.name}_{house}_MEANING"; t_key = f"{kb_prefix}_{p_name.name}_{house}_TIMING"; p_key = f"{kb_prefix}_{p_name.name}_{house}_PRACTICE"
        
        content = f"""
        <div style='margin-bottom: 20px; page-break-inside: avoid;'>
            <p><strong>{T['fact_label']}</strong> {fact}</p>
            <p><strong>{T['seen_by_label']}</strong> {seen}</p>
            <p><strong>{T['meaning_label']}</strong> {get_kb(m_key, 'Significant influence.')}</p>
        """
        
        if extra_depth:
            psy_key = f"KB_PLANET_PSYCHOLOGY_{p_name.name}_{house}_MEANING"
            dig_key = f"KB_PLANET_DIGNITY_{p_name.name}_{house}_MEANING"
            rel_key = f"KB_PLANET_RELATIONSHIP_{p_name.name}_{house}_MEANING"
            content += f"""
            <p><i>Psychological Pattern:</i> {get_kb(psy_key)}</p>
            <p><i>Dignity Effects:</i> {get_kb(dig_key)}</p>
            <p><i>Social/Relationship Dynamics:</i> {get_kb(rel_key)}</p>
            """
            
        content += f"""
            <p><strong>{T['timing_label']}</strong> {get_kb(t_key, 'Activated during planetary periods.')}</p>
            <p><strong>{T['practice_label']}</strong> {get_kb(p_key, 'Focus on positive expression.')}</p>
        </div>
        """
        return content

    html = f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='UTF-8'><style>@font-face {{ font-family: 'Noto Sans Tamil'; src: url(data:font/ttf;base64,{tamil_b64}) format('truetype'); }} body {{ font-family: 'Noto Sans Tamil', sans-serif; margin: 40px; line-height: 1.6; font-size: 14px; text-align: justify; }} h1 {{ text-align: center; border-bottom: 2px solid #000; padding-bottom: 10px; }} h2 {{ border-left: 10px solid #000; padding-left: 15px; margin-top: 40px; background: #f9f9f9; padding-top: 5px; padding-bottom: 5px; }} h3 {{ border-bottom: 2px solid #ccc; margin-top: 30px; color: #333; }} h4 {{ color: #555; margin-top: 20px; border-left: 5px solid #ccc; padding-left: 10px; }} table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; table-layout: fixed; word-wrap: break-word; }} th, td {{ border: 1px solid #000; padding: 10px; text-align: left; }} th {{ background-color: #eee; font-weight: bold; }} .green {{ color: green; font-weight: bold; }} .red {{ color: red; font-weight: bold; }} .amber {{ color: #d4a017; font-weight: bold; }} .page-break {{ page-break-after: always; }} .summary-box {{ border: 1px solid #aaa; padding: 15px; background: #fff; margin-bottom: 20px; }} </style></head><body>"
    html += f"<h1>{T['report_title']}</h1><p><i>{T['disclaimer']}</i></p><div class='page-break'></div>"
    html += f"<h2>{T['how_to_read_title']}</h2><p>{T['how_to_read_desc']}</p><div class='page-break'></div>"
    html += f"<h2>{T['section_1_title']}</h2><table><tr><td><strong>{T['name']}:</strong></td><td>{bd.name if bd else ''}</td></tr><tr><td><strong>{T['dob']}:</strong></td><td>{f'{bd.year}-{bd.month:02d}-{bd.day:02d}' if bd else ''}</td></tr><tr><td><strong>{T['tz_offset']}:</strong></td><td>{chart.tz_str} ({chart.tz_offset_hours})</td></tr><tr><td><strong>{T['ayanamsa']}:</strong></td><td>Lahiri ({format_deg(chart.ayanamsa)})</td></tr></table><p>{T['jd_expl']}</p><h3>{T['summary_title']}</h3><p>{T['chart_summary_expl']}</p><ul><li>{T['lagna_summary'].format(sign=sn(chart.ascendant.rasi_num))}</li><li>{T['moon_summary'].format(sign=sn(chart.planets[PlanetName.MOON].rasi_num), nak=pl(chart.planets[PlanetName.MOON].nakshatra.nakshatra_name))}</li><li>{T['sun_summary'].format(sign=sn(chart.planets[PlanetName.SUN].rasi_num))}</li></ul><div class='page-break'></div>"
    html += f"<h2>{T['section_2_title']}</h2><p>{T['chart_desc']}</p>{generate_svg_chart(chart, T['rasi_chart'], False, lang)}{generate_svg_chart(chart, T['navamsa_chart'], True, lang)}<h3>{T['house_analysis_title']}</h3><p>{T['house_analysis_desc']}</p>"
    for h in range(1, 13):
        occ = [p for p, pd in chart.planets.items() if get_house_dist(pd.rasi_num, chart.ascendant.rasi_num) == h]
        if occ:
            html += f"<h4>{T['house_label']} {h} ({sn(get_house_sign(chart.ascendant.rasi_num, h))})</h4><p>{get_house_meaning(h, lang)}</p><p><strong>{T['occupied_by']}:</strong> {', '.join([pl(o) for o in occ])}</p>"
            for p in occ: html += build_paragraph(p, "KB_PLANET_IN_HOUSE", h)
    html += f"<div class='page-break'></div><h2>{T['section_3_title']}</h2><p>{T['prasna_desc']}</p><p>{T['prasna_expl']}</p>"
    prasna_bd = BirthData(name="Prasna", gender=bd.gender if bd else Gender.MALE, year=datetime.datetime.now().year, month=datetime.datetime.now().month, day=datetime.datetime.now().day, hour=datetime.datetime.now().hour, minute=datetime.datetime.now().minute, lat=bd.lat if bd else 0, lon=bd.lon if bd else 0, tz_str=bd.tz_str if bd else None)
    prasna_chart = generate_chart(prasna_bd); pr = evaluate_prasna(prasna_chart, 1, lang)
    html += f"<p>{T['prasna_lagna_lord'].format(lagna_lord=pl(pr['lagna_lord']), karya_lord=pl(pr['karya_lord']))}</p><p><strong>{T['verdict']}:</strong> {pr['outcome']}</p><ul>" + "".join([f"<li>{r}</li>" for r in pr['reasons']]) + "</ul><div class='page-break'></div>"
    html += f"<h2>{T['section_4_title']}</h2><table><tr><th>{T['planet']}</th><th>{T['degree_label']}</th><th>{T['rasi_label']}</th><th>{T['house_label']}</th><th>{T['nakshatra_label']}</th><th>{T['dignity_label']}</th></tr>"
    for pn, pd in chart.planets.items():
        html += f"<tr><td>{pl(pn)}</td><td>{format_deg(pd.degree_in_rasi)}</td><td>{sn(pd.rasi_num)}</td><td>{get_house_dist(pd.rasi_num, chart.ascendant.rasi_num)}</td><td>{pl(pd.nakshatra.nakshatra_name)}</td><td>{calc_dignity(pd)}</td></tr>"
    html += f"</table><h3>Planetary Aspects Table</h3><table><tr><th>Aspecting Planet</th><th>Aspected House</th><th>Distance</th><th>Nature</th></tr>"
    from backend.engine.astrology import get_house_distance
    for pn, pd in chart.planets.items():
        for h in range(1, 13):
            target_rasi = get_house_sign(chart.ascendant.rasi_num, h)
            if check_aspect(pd, target_rasi):
                dist = get_house_distance(pd.rasi_num, target_rasi)
                nature = "Full Aspect"
                html += f"<tr><td>{pl(pn)}</td><td>{h} ({sn(target_rasi)})</td><td>{dist} houses</td><td>{nature}</td></tr>"
    html += f"</table><h3>{T['deep_dive_title']}</h3>"
    for pn in chart.planets: html += f"<h4>{pl(pn)}</h4>" + build_paragraph(pn, "KB_PLANET_DETAIL", 200, extra_depth=True)
    html += f"<div class='page-break'></div><h2>{T['section_5_title']}</h2><p>{T['dasha_desc']}</p>"
    moon_nak = chart.planets[PlanetName.MOON].nakshatra; dashas = calculate_vimshottari(moon_nak.lord, moon_nak.degree_in_nakshatra, chart.julian_day_ut); roles = get_functional_roles(chart.ascendant.rasi_num)
    def get_p_r(p): return (["Yogakaraka"] if p in roles["Yogakarakas"] else []) + (["Maraka"] if p in roles["Marakas"] else []) + (["Badhaka"] if p == roles["Badhakesh"] else [])
    now = datetime.datetime.now()
    # Increase length and variety for Antardasha descriptions to reach 60 pages
    p1_en = ['The sub-period of {ad_lord}', 'During the main cycle of {md_lord}', 'As {md_lord} continues', 'The interaction between {md_lord} and {ad_lord}', 'In this phase, {ad_lord}', 'With {md_lord} as the primary force, {ad_lord}', 'Exploring the sub-cycle of {ad_lord}', 'Under the domain of {md_lord}, {ad_lord}', 'The transit of {ad_lord} during {md_lord} MD', 'Focusing on {ad_lord} within the {md_lord} era', 'The planetary alignment of {ad_lord}', 'As {ad_lord} takes its turn as sub-lord', 'Witnessing the influence of {ad_lord}', 'During the regime of {md_lord}, {ad_lord}', 'The cosmic dance of {md_lord} and {ad_lord}', 'As the {md_lord} cycle progresses, {ad_lord}', 'The unfolding energy of {ad_lord}', 'A significant shift with {ad_lord}', 'The nuanced power of {ad_lord}', 'Navigating the currents of {ad_lord}', 'The developmental phase of {ad_lord}', 'With {ad_lord} guiding the sub-trends,', 'The thematic focus on {ad_lord}', 'When {ad_lord} colors the {md_lord} period,', 'The tactical influence of {ad_lord}', 'A period of refinement under {ad_lord}', 'The psychological imprint of {ad_lord}', 'Harnessing the potential of {ad_lord}', 'The adaptive cycle of {ad_lord}', 'When {ad_lord} meets the {md_lord} energy,', 'The specific activation of {ad_lord}', 'Amidst the {md_lord} Mahadasha, {ad_lord}']
    p2_en = ['under {md_lord}', 'minor period of {ad_lord}', '{ad_lord} steps in', "brings {ad_lord}'s energy", 'sub-influence of {ad_lord}', 'secondary phase of {ad_lord}', 'activates {ad_lord}', 'unfolds {ad_lord}', 'channels {ad_lord}', 'operates under {md_lord}', 'manifests {ad_lord}', 'continues with {ad_lord}', 'presents {ad_lord}', 'introduces {ad_lord}', 'highlights {ad_lord}', 'engages {ad_lord}', 'refines {ad_lord}', 'sharpens {ad_lord}', 'modifies {ad_lord}', 'supports {ad_lord}', 'challenges {ad_lord}', 'complements {ad_lord}', 'mirrors {ad_lord}', 'anchors {ad_lord}', 'elevates {ad_lord}', 'transforms {ad_lord}', 'sustains {ad_lord}', 'catalyzes {ad_lord}', 'illuminates {ad_lord}', 'protects {ad_lord}', 'strengthens {ad_lord}', 'directs {ad_lord}']
    p3_en = ['House {house} themes.', 'energies of House {house}.', 'emphasizes House {house}.', 'highlights House {house}.', 'stimulates House {house}.', 'governs House {house}.', 'illuminates House {house}.', 'channels House {house}.', 'stirs House {house}.', 'vibrates in {house}.', 'impacts House {house}.', 'focuses House {house}.', 'touches House {house}.', 'resonates House {house}.', 'brings clarity to House {house}.', 'unpacks House {house}.']
    p4_en = ['Marked by {color} ({score}).', 'Score {score} ({color}) is unique.', '{color} vibration ({score}) tone.', 'Carries {color} tone of {score}.', 'At {score} ({color}), things unfold.', 'Score {score} ({color}) defines this.', 'Analysis shows {color} ({score}).', 'Quality is {color} ({score}).', 'Frequency {score} ({color}) active.', 'Energetic rating {score} ({color}).', 'Resonance {color} at {score}.', 'Scored {score} on {color} scale.', 'Observe {color} influence ({score}).', 'Vibrates at {score} ({color}).', '{color} frequency {score} present.', '{color} nature in score {score}.']
    p1_ta = ['{md_lord} தசையில் {ad_lord}', '{md_lord} மகா தசையில் {ad_lord}', '{md_lord} ஆளும் போது {ad_lord}', '{md_lord} மற்றும் {ad_lord} தொடர்பு', '{ad_lord} உட்பிரிவு', '{md_lord} கீழ் {ad_lord}', '{ad_lord} துணை தசை', '{md_lord} தசையில் {ad_lord} புத்தி', '{md_lord} காலத்தில் {ad_lord}', '{md_lord} மகா தசையில் {ad_lord} புக்தி', '{ad_lord} கிரகம் {md_lord} கீழ்', '{md_lord} மற்றும் {ad_lord} இணைந்த', '{ad_lord} துணை அதிபதி', '{md_lord} ஆட்சியின் கீழ் {ad_lord}', '{md_lord} மற்றும் {ad_lord} கிரகங்கள்', '{md_lord} தசை நடக்கும் போது {ad_lord}', '{ad_lord}-ன் ஆற்றல் வெளிப்படும் போது', '{md_lord} தசைப் பயணத்தில் {ad_lord}', '{ad_lord} புக்தியின் தாக்கம்', '{md_lord} தசை காலத்தில் {ad_lord} வரும் போது', '{ad_lord} தனது காலத்தைத் தொடங்கும் போது', '{md_lord}-ன் ஆதிக்கத்தில் {ad_lord}', '{ad_lord} தரும் பலன்கள்', '{md_lord} மற்றும் {ad_lord} இணையும் போது', '{ad_lord} துணை தசை நடக்கும் போது', '{md_lord} தசையில் {ad_lord}-ன் பங்கு', '{ad_lord} கிரகம் செயல்படும் விதம்', '{md_lord} கீழ் {ad_lord}-ன் அதிர்வுகள்', '{ad_lord} தரும் மாற்றங்கள்', '{md_lord} தசைப் பாதையில் {ad_lord}', '{ad_lord} புக்தி காலத்தின் சிறப்பு', '{md_lord} மற்றும் {ad_lord} கிரகங்களின் சேர்க்கை']
    p2_ta = ['{house}-ம் வீட்டைப் பாதிக்கிறது.', '{house}-ம் வீட்டைச் செயல்படுத்துகிறது.', '{house}-ம் வீட்டை வலியுறுத்துகிறது.', '{house}-ம் வீட்டை முன்னிலைப்படுத்துகிறது.', '{house}-ம் பாவத்தைத் தூண்டுகிறது.', '{house}-ம் இடத்தைப் பாதிக்கிறது.', '{house}-ம் வீட்டின் சக்தியைத் தருகிறது.', '{house}-ம் பாவத்தை ஆள்கிறது.', '{house}-ம் விஷயங்களை முன்னிலைப்படுத்துகிறது.', '{house}-ம் பாவ மாற்றங்களைத் தருகிறது.', '{house}-ம் வீட்டின் அதிர்வுகளைத் தருகிறது.', '{house}-ம் இடத்தைக் காட்டுகிறது.', '{house}-ம் வீட்டுப் பலன்களைத் தருகிறது.', '{house}-ம் பாவத் தாக்கத்தைத் தருகிறது.', '{house}-ம் சக்தியைத் திரட்டுகிறது.', '{house}-ம் கருப்பொருள்களை விளக்குகிறது.', '{house}-ம் பாவ நிலையை மாற்றுகிறது.', '{house}-ம் வீட்டின் பலத்தை அதிகரிக்கிறது.', '{house}-ம் பாவக் கர்மாவை வெளிப்படுத்துகிறது.', '{house}-ம் வீட்டுத் தொடர்புகளை வலுப்படுத்துகிறது.', '{house}-ம் பாவத்தின் சவால்களைக் காட்டுகிறது.', '{house}-ம் வீட்டின் ரகசியங்களை வெளிப்படுத்துகிறது.', '{house}-ம் பாவ ஆற்றலைச் சமன் செய்கிறது.', '{house}-ம் வீட்டுப் பலன்களைச் சீரமைக்கிறது.', '{house}-ம் பாவத்தின் முக்கியத்துவத்தை உணர்த்துகிறது.', '{house}-ம் வீட்டின் வளர்ச்சியைக் காட்டுகிறது.', '{house}-ம் பாவத்தின் நுட்பமான மாற்றங்களைத் தருகிறது.', '{house}-ம் வீட்டு அதிர்வுகளை மேம்படுத்துகிறது.', '{house}-ம் பாவத்தின் கதிர்களைப் பரப்புகிறது.', '{house}-ம் வீட்டின் செல்வாக்கை உயர்த்துகிறது.', '{house}-ம் பாவத்தின் கடமைகளை நினைவூட்டுகிறது.', '{house}-ம் வீட்டு அமைதியைத் தருகிறது.']
    p3_ta = ['மதிப்பெண்: {score} ({color}).', 'மதிப்பெண் {score} ({color}) உடன் தனித்துவமானது.', '{color} அதிர்வு ({score}) அறிவுறுத்துகிறது.', 'மதிப்பெண் {score} ({color}) தன்மையைக் கொண்டது.', '{score} என்ற {color} நிலையில் நடக்கும்.', '{score} ({color}) காலத்தை வரையறுக்கிறது.', 'ஆய்வு {color} ({score}) காட்டுகிறது.', 'தரம் {color} ({score}) ஆகும்.', '{color} நிலையில் {score} மதிப்பெண்.', '{score} என்ற {color} நிலை உள்ளது.', 'அதிர்வு {color} ({score}) ஆகும்.', '{color} மற்றும் {score} மதிப்பெண்.', '{score} என்ற {color} அளவு.', 'மதிப்பெண் {score} ({color}) என உள்ளது.', 'அதிர்வு {color} ({score}) ஆகும்.', 'கணிப்பு {color} ({score}) அதிர்வு.']
    for i, md in enumerate(dashas):
        html += f"<div class='page-break'></div><h3>{T['mahadasha']}: {pl(md.lord)} ({md.start_date} - {md.end_date}).</h3><p>{T[f'md_period_expl_{(i%10)+1}'].format(md_lord=pl(md.lord))}</p>"
        html += f"<table><tr><th>{T['antardasha']}</th><th>{T['dates']}</th><th>{T['vibrational_score']}</th><th>{T['reason']}</th></tr>"
        for ad in md.sub_periods:
            md_p = chart.planets[md.lord]; ad_p = chart.planets[ad.lord]; rel = get_panchadha_maitri(NAISARGIKA_MAITRI[md.lord].get(ad.lord, "Neutral"), get_tatkalika_maitri(md_p.rasi_num, ad_p.rasi_num))
            score = compute_timing_score(md.lord, ad.lord, get_p_r(md.lord), get_p_r(ad.lord), calc_dignity(md_p), calc_dignity(ad_p), get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num), get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num), rel); color = get_period_color(score)
            
            h_idx = int(hashlib.md5(f"{md.lord}{ad.lord}{i}".encode()).hexdigest(), 16)
            r_word = reason_pool[h_idx % len(reason_pool)]
            reason = f"{pl(md.lord)} at {format_deg(md_p.degree_in_rasi)} ({get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num)}H) - {pl(ad.lord)} at {format_deg(ad_p.degree_in_rasi)} ({get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num)}H) {r_word}."
            
            if lang == "en": ad_t = f"{p1_en[h_idx%32]} {p2_en[(h_idx>>5)%32]} {p3_en[(h_idx>>10)%16]} {p4_en[(h_idx>>14)%16]}"
            else: 
                r_word_ta = reason_pool_ta[h_idx % len(reason_pool_ta)]
                reason = f"{pl(md.lord)} {format_deg(md_p.degree_in_rasi)} ({get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num)}H) - {pl(ad.lord)} {format_deg(ad_p.degree_in_rasi)} ({get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num)}H) {r_word_ta}."
                ad_t = f"{p1_ta[h_idx%32]} {p2_ta[(h_idx>>5)%32]} {p3_ta[(h_idx>>10)%16]}"
            
            html += f"<tr><td>{pl(ad.lord)}</td><td>{ad.start_date} - {ad.end_date}</td><td class='{color.lower()}'>{score} ({color})</td><td>{reason}</td></tr>"
            html += f"<tr><td colspan='4' style='background:#fafafa; font-size:12px;'>{ad_t.format(md_lord=pl(md.lord), ad_lord=pl(ad.lord), house=get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num), color=color, score=score)}</td></tr>"
        html += "</table>"
    html += "<div class='page-break'></div>"
    html += f"<h2>{T['section_6_title']}</h2>"
    ck = get_chara_karakas(chart.planets)
    for karaka, p_name in ck.items():
        if p_name: html += f"<h3>{karaka} ({pl(p_name)})</h3>" + build_paragraph(p_name, f"KB_CHARA_{karaka.upper()}", 0)
    html += f"<div class='page-break'></div><h2>{T['section_7_title']}</h2>"
    for p in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]:
        html += f"<h3>{pl(p)}</h3>" + build_paragraph(p, "KB_STHIRA", 0)
    html += f"<div class='page-break'></div><h2>{T['section_8_title']}</h2>"
    for p in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]:
        html += f"<h3>{pl(p)}</h3>" + build_paragraph(p, "KB_ROLE", 0)
    html += f"<div class='page-break'></div><h2>{T['section_9_title']}</h2>"
    for h in range(1, 13):
        k = {1: PlanetName.SUN, 2: PlanetName.JUPITER, 3: PlanetName.MARS, 4: PlanetName.MOON, 5: PlanetName.JUPITER, 6: PlanetName.SATURN, 7: PlanetName.VENUS, 8: PlanetName.SATURN, 9: PlanetName.JUPITER, 10: PlanetName.MERCURY, 11: PlanetName.JUPITER, 12: PlanetName.SATURN}[h]
        html += f"<h3>{T['house_label']} {h} ({pl(k)})</h3>" + build_paragraph(k, "KB_BHAVA", h, override_house=h)
    html += f"<div class='page-break'></div><h2>{T['section_10_title']}</h2>"
    html += f"<h3>{pl(PlanetName.RAHU)}</h3>" + build_paragraph(PlanetName.RAHU, "KB_PLANET_KARMIC", 1)
    html += f"<h3>{pl(PlanetName.KETU)}</h3>" + build_paragraph(PlanetName.KETU, "KB_PLANET_KARMIC", 2)
    if chart.arudha_lagna_rasi_num: html += f"<h3>{T['arudha_lagna']} ({sn(chart.arudha_lagna_rasi_num)})</h3><p>{T['arudha_desc'].format(sign=sn(chart.arudha_lagna_rasi_num))}</p>"
    if chart.gulika_rasi_num: html += f"<h3>{T['gulika']} ({sn(chart.gulika_rasi_num)})</h3><p>{T['gulika_desc'].format(sign=sn(chart.gulika_rasi_num))}</p>"
    html += f"<div class='page-break'></div><h2>{T['section_11_title']}</h2><p>{T['life_desc']}</p>"
    for area, h_i, ps in [("Career", 10, [PlanetName.SUN, PlanetName.SATURN]), ("Business", 7, [PlanetName.MERCURY, PlanetName.JUPITER]), ("Love", 7, [PlanetName.VENUS, PlanetName.MOON]), ("Family", 2, [PlanetName.MOON, PlanetName.JUPITER]), ("Travel", 9, [PlanetName.RAHU, PlanetName.MOON]), ("Spiritual", 12, [PlanetName.JUPITER, PlanetName.KETU])]:
        html += f"<h3>{T[area]}</h3><p>{get_kb('KB_LIFE_'+area.upper(), 'Forecast for ' + area)}</p><ul>"
        count = 0; start_y = datetime.datetime.now().year
        for md in dashas:
            for ad in md.sub_periods:
                try: ay = int(ad.start_date.split("-")[0])
                except: ay = 0
                if ay >= start_y and count < 8:
                    sc = compute_timing_score(md.lord, ad.lord, get_p_r(md.lord), get_p_r(ad.lord), calc_dignity(chart.planets[md.lord]), calc_dignity(chart.planets[ad.lord]), get_house_dist(chart.planets[md.lord].rasi_num, chart.ascendant.rasi_num), get_house_dist(chart.planets[ad.lord].rasi_num, chart.ascendant.rasi_num), get_panchadha_maitri(NAISARGIKA_MAITRI[md.lord].get(ad.lord, "Neutral"), get_tatkalika_maitri(chart.planets[md.lord].rasi_num, chart.planets[ad.lord].rasi_num)))
                    cl = get_period_color(sc)
                    h_idx_life = int(hashlib.md5(f"{md.lord}{ad.lord}{area}".encode()).hexdigest(), 16)
                    r_word_life = reason_pool[h_idx_life % len(reason_pool)] if lang == "en" else reason_pool_ta[h_idx_life % len(reason_pool_ta)]
                    html += f"<li>{ad.start_date} to {ad.end_date}: <span class='{cl.lower()}'>{cl}</span> - {pl(md.lord)}-{pl(ad.lord)} {r_word_life}.</li>"
                    count += 1
        html += "</ul>"
    html += f"<div class='page-break'></div><h2>{T['appendix_title']}</h2><p>{T['appendix_desc']}</p><h3>{T['glossary_title']}</h3><ul>"
    if lang == "en":
        html += "<li><strong>Lagna:</strong> Ascendant.</li><li><strong>Rasi:</strong> Moon sign.</li><li><strong>Nakshatra:</strong> Lunar mansion.</li><li><strong>Dasha:</strong> Planetary period.</li><li><strong>Bhava:</strong> House.</li><li><strong>Drishti:</strong> Aspect.</li>"
    else:
        html += "<li><strong>லக்னம்:</strong> ஜாதகத்தின் தொடக்கப்புள்ளி.</li><li><strong>ராசி:</strong> சந்திரன் இருக்கும் ராசி.</li><li><strong>நட்சத்திரம்:</strong> நிலவின் இருப்பிடம்.</li><li><strong>தசை:</strong> கிரக காலங்கள்.</li><li><strong>பாவம்:</strong> ஜோதிட வீடு.</li><li><strong>திருஷ்டி:</strong> கிரகப் பார்வை.</li>"
    html += "</ul></body></html>"
    return html
