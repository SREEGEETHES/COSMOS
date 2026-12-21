import os
import datetime
import math
import base64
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
        "jd_expl": "The <strong>Julian Day</strong> is used for precise orbital calculations, providing a continuous count of days since the beginning of the Julian Period. The <strong>Ayanamsa</strong> (Lahiri) ensures sidereal accuracy as per South Indian tradition, accounting for the precession of the equinoxes. These technical details form the backbone of your chart's mathematical precision.",
        "chart_summary_expl": "Your chart reveals a unique combination of planetary energies. The Lagna, Moon, and Sun are the three pillars of your astrological identity. Together, they describe your physical form, your mental state, and your soul's purpose. In the following sections, we will explore these influences in greater depth, starting with your Rasi and Navamsa charts.",
        "section_1_title": "1. User details",
        "name": "Name",
        "gender": "Gender",
        "dob": "Date of Birth",
        "tob": "Time of Birth",
        "pob": "Place of Birth",
        "tz_offset": "Timezone Offset",
        "jd": "Julian Day (UT)",
        "ayanamsa": "Ayanamsa",
        "summary_title": "Astro-Psychological Summary",
        "lagna_summary": "Lagna (Ascendant) in {sign}: This represents your physical body and core self. It is the filter through which you experience the world and determines the foundational structure of your life path.",
        "moon_summary": "Moon in {sign} ({nak} Nakshatra): Governs your mind and emotions. It reflects your subconscious needs, emotional responses, and the way you process your internal reality.",
        "sun_summary": "Sun in {sign}: Represents your soul and core identity. It signifies your willpower, vitality, and the central purpose of your existence in this lifetime.",
        "section_2_title": "2. Charts",
        "chart_desc": "The South Indian format presents signs clockwise starting from Aries (top left second box). This visual representation helps in identifying planetary relationships and house placements at a glance. Vedic charts are sidereal, meaning they align with the actual constellations in the sky.",
        "rasi_chart": "Rasi Chart (D1)",
        "navamsa_chart": "Navamsa Chart (D9)",
        "house_analysis_title": "House Analysis",
        "house_analysis_desc": "Each house represents a specific area of life, from your physical appearance (1st house) to your spiritual liberation (12th house). The planets residing in these houses activate their themes and bring unique karmic lessons to the surface.",
        "section_3_title": "3. Prasna (Horary Astrology)",
        "prasna_desc": "Prasna is a unique branch of Vedic astrology that analyzes a specific moment or a question. It captures the celestial energy of the moment to provide guidance on a specific query. By analyzing the Lagna and relevant house lords at the time of the question, we can determine the likely outcome.",
        "prasna_expl": "Prasna, also known as Horary astrology, is a powerful tool for obtaining clear answers to pressing questions. Unlike the natal chart, which represents the overall life pattern, a Prasna chart is a snapshot of the current cosmic state. It reveals the immediate potential and the obstacles surrounding your query. By looking at the Lagna (the moment's anchor) and the Karya Bhava (the house related to the question), an astrologer can determine the success or failure of the endeavor. This section provides a basic evaluation based on these traditional principles. The energy of the moment when a question is sincerely asked often contains the seed of its own answer.",
        "prasna_lagna_lord": "Lagna Lord ({lagna_lord}) and Karya Lord ({karya_lord}).",
        "verdict": "Verdict",
        "section_4_title": "4. Planet Positions",
        "deep_dive_title": "Planetary Deep-Dive",
        "section_5_title": "5. Dasha-Bhukti (Life Timeline)",
        "dasha_desc": "The Vimshottari Dasha system is a highly accurate timing technique that maps the 120-year cycle of planetary influences. It determines which planet is currently the primary influencer of your life path. Each period, or Mahadasha, brings a major shift in focus and energy.",
        "md_period_expl_1": "This period of {md_lord} represents a major lifecycle in your chart.",
        "md_period_expl_2": "The main cycle of {md_lord} brings a shift in your life direction.",
        "md_period_expl_3": "During this phase governed by {md_lord}, you will experience significant growth.",
        "md_period_expl_4": "The influence of {md_lord} becomes the dominant force during these years.",
        "ad_expl_1": "The sub-period of {ad_lord} under the main cycle of {md_lord} brings a focus to House {house} themes. This phase is marked by a {color} vibrational score of {score}. You should expect to see developments in areas governed by {ad_lord}, specifically in {sign}. It is a time for {action}. Vedic astrology teaches that the bhukti lord (sub-lord) acts as the operative agent of the mahadasha lord.",
        "ad_expl_2": "During the main cycle of {md_lord}, the minor period of {ad_lord} activates the energies of House {house}. With a {color} score of {score}, this time period highlights {sign} matters. {action} is advised during this phase as {ad_lord} manifests its inherent qualities.",
        "ad_expl_3": "As {md_lord} continues its major influence, {ad_lord} steps in as a sub-lord to emphasize House {house}. The {color} vibration ({score}) suggests that {sign} related activities will take center stage. Focus on {action} as the sub-lord operates.",
        "ad_expl_4": "The interaction between {md_lord} and {ad_lord} brings the themes of House {house} to the forefront. This period carries a {color} vibrational tone of {score}. Your journey through {sign} will require {action}.",
        "ad_action": "action",
        "ad_careful_observation": "careful observation",
        "dasha_reason_template": "{md_lord} at {md_deg} ({md_house}H) - {ad_lord} at {ad_deg} ({ad_house}H) influence.",
        "pd_reason_template_1": "Micro-period of {pd_lord} acts as a catalyst for day-to-day events.",
        "pd_reason_template_2": "The sub-sub period of {pd_lord} influences your immediate daily experiences.",
        "pd_reason_template_3": "As {pd_lord} governs this brief phase, small changes are expected.",
        "pd_reason_template_4": "The micro-influence of {pd_lord} highlights subtle shifts in energy.",
        "section_6_title": "6. 7 Chara Karakas",
        "chara_desc": "The 7 Chara Karakas are soul-level significators based on the longitudinal degrees of planets. They represent different aspects of your soul's journey and karmic lessons.",
        "section_7_title": "7. Sthira Karakas",
        "sthira_desc": "Sthira Karakas are fixed significators that represent stable roles and archetypal energies in your life, such as parents, siblings, and intelligence.",
        "section_8_title": "8. Functional roles",
        "functional_desc": "Functional roles are determined by your specific Lagna (Ascendant). They identify planets that act as Yogakarakas, Marakas, or Badhakas.",
        "section_9_title": "9. Bhava Karakas",
        "bhava_desc": "Bhava Karakas are natural significators of the 12 houses. This section analyzes how these natural significators are placed in your specific chart.",
        "section_10_title": "10. Karmic & Subconscious drivers",
        "karmic_desc": "This section explores deeper karmic influences, including the Rahu/Ketu axis, Atmakaraka, and the 8th and 12th houses.",
        "section_11_title": "11. Life-area forecasts",
        "life_desc": "Detailed forecast for different life areas such as career, business, love, and spirituality for the next 15 years.",
        "appendix_title": "Appendix: Glossary & Methodology",
        "appendix_desc": "Calculations rely on Swiss Ephemeris (Lahiri Ayanamsa, Mean Node). A 365.2425-day year is used for dasha calculations. This report uses the Whole Sign House system.",
        "how_to_read_title": "How to Read this Report",
        "how_to_read_desc": "Welcome to your personal cosmic guide. This report is designed for complete beginners. Each section starts with a primer on the concept, followed by the analysis specific to your chart. Look for the 'Vibrational Score' (Green/Amber/Red) to understand the timing of events. The core of your chart is built around three anchors: your Lagna (physical self), your Moon (mind), and your Sun (soul).",
        "glossary_title": "Glossary of Terms",
        "current": "(Current)",
        "vibrational_score": "Vibrational Score",
        "reason": "Reason",
        "house_label": "House",
        "nakshatra_label": "Nakshatra",
        "pada_label": "Pada",
        "degree_label": "Degree",
        "rasi_label": "Rasi",
        "rasi_lord_label": "Rasi Lord",
        "nak_lord_label": "Nak. Lord",
        "retro_label": "Retro",
        "dignity_label": "Dignity",
        "yes": "Yes",
        "no": "No",
        "mahadasha": "Mahadasha",
        "antardasha": "Antardasha",
        "dates": "Dates",
        "pratyantardasha": "Pratyantardasha",
        "occupied_by": "This house is occupied by",
        "planet": "Planet",
        "male": "Male",
        "female": "Female",
        "fact_label": "FACT:",
        "seen_by_label": "SEEN BY:",
        "meaning_label": "MEANING:",
        "timing_label": "TIMING:",
        "practice_label": "PRACTICE:",
        "Career": "Career",
        "Business": "Business",
        "Love": "Love",
        "Family": "Family",
        "Travel": "Travel",
        "Spiritual": "Spiritual",
        "arudha_lagna": "Arudha Lagna",
        "gulika": "Gulika",
        "arudha_desc": "Your Arudha Lagna falls in {sign}. This sign represents your image in the eyes of the public and how the world perceives your personality and achievements.",
        "gulika_desc": "Gulika is stationed in {sign}. Traditionally, Gulika represents subconscious drivers and karmic debts that may manifest as unexplained obstacles or deep-seated behavioral patterns.",
        "sv_p1_1": "Regarding {p_str},",
        "sv_p1_2": "For {p_str},",
        "sv_p1_3": "As for {p_str},",
        "sv_p1_4": "The planet {p_str}",
        "sv_p1_5": "Looking at {p_str}",
        "sv_p1_6": "In your chart, {p_str}",
        "sv_p1_7": "The natal position of {p_str}",
        "sv_p1_8": "Considering the influence of {p_str},",
        "sv_p1_9": "Analyzing the placement of {p_str},",
        "sv_p1_10": "In the cosmic arrangement, {p_str}",
        "sv_p2_1": "occupies {s_str}",
        "sv_p2_2": "is in {s_str}",
        "sv_p2_3": "sits in {s_str}",
        "sv_p2_4": "is located in {s_str}",
        "sv_p2_5": "resides in {s_str}",
        "sv_p2_6": "is stationed in {s_str}",
        "sv_p2_7": "dwells in {s_str}",
        "sv_p2_8": "has its presence in {s_str}",
        "sv_p2_9": "is anchored within {s_str}",
        "sv_p2_10": "finds its home in {s_str}",
        "sv_p3_1": "at {degree}",
        "sv_p3_2": "exactly at {degree}",
        "sv_p3_3": "positioned at {degree}",
        "sv_p3_4": "at a longitude of {degree}",
        "sv_p3_5": "at {degree} of the sign",
        "sv_p3_6": "specifically at the {degree} mark,",
        "sv_p3_7": "reaching {degree} precisely,",
        "sv_p4_1": "within House {house}.",
        "sv_p4_2": "in your {house} House.",
        "sv_p4_3": "falling in House {house}.",
        "sv_p4_4": "situated in House {house}.",
        "sv_p4_5": "residing in the {house} House.",
        "sv_p4_6": "governing themes of the {house} House.",
        "sv_p4_7": "influencing the {house} House sector.",
        "sv_p5_1": "It is in {nakshatra_name} nakshatra",
        "sv_p5_2": "Residing in {nakshatra_name}",
        "sv_p5_3": "Placed in {nakshatra_name}",
        "sv_p5_4": "Found in {nakshatra_name}",
        "sv_p5_5": "Inhabiting {nakshatra_name}",
        "sv_p6_1": "(Pada {pada}),",
        "sv_p6_2": "in the {pada} pada,",
        "sv_p6_3": "in pada {pada},",
        "sv_p6_4": "at pada {pada},",
        "sv_p7_retro": "moving retrograde",
        "sv_p7_direct": "moving direct",
        "sv_p8_1": "and holding {dignity} status.",
        "sv_p8_2": "possessing {dignity} dignity.",
        "sv_p8_3": "with {dignity} status.",
        "sv_p8_4": "and attaining {dignity} strength.",
        "aspect_indep_p1_1": "It functions",
        "aspect_indep_p1_2": "This placement works",
        "aspect_indep_p1_3": "The energy operates",
        "aspect_indep_p2_1": "independently",
        "aspect_indep_p2_2": "on its own",
        "aspect_indep_p2_3": "solitarily",
        "aspect_indep_p3_1": "as it receives",
        "aspect_indep_p3_2": "receiving",
        "aspect_indep_p3_3": "encountering",
        "aspect_indep_p4_1": "no major",
        "aspect_indep_p4_2": "zero",
        "aspect_indep_p4_3": "hardly any",
        "aspect_indep_p5_1": "aspects.",
        "aspect_indep_p5_2": "planetary gazes.",
        "aspect_indep_p5_3": "incoming drishtis.",
        "aspect_infl_p1_1": "It is",
        "aspect_infl_p1_2": "The point is",
        "aspect_infl_p1_3": "This location is",
        "aspect_infl_p2_1": "influenced by",
        "aspect_infl_p2_2": "receiving aspects from",
        "aspect_infl_p2_3": "watched by",
        "aspect_infl_p3_1": "This further",
        "aspect_infl_p3_2": "This additionally",
        "aspect_infl_p3_3": "This significantly",
        "aspect_infl_p4_1": "modifies",
        "aspect_infl_p4_2": "colors",
        "aspect_infl_p4_3": "shapes",
        "aspect_infl_p5_1": "the results.",
        "aspect_infl_p5_2": "the outcome.",
        "aspect_infl_p5_3": "the vibrational tone.",
    },
    "ta": {
        "report_title": "ஜோதிட பிரபஞ்சம் (Jyotish Cosmos Report)",
        "disclaimer": "மறுப்பு: இது ஒரு கல்வி கருவி. இது மருத்துவம், சட்டம் அல்லது நிதி ஆலோசனை அல்ல. ஜோதிடம் ஒரு நம்பிக்கை சார்ந்த கட்டமைப்பு. ஒவ்வொரு தொடக்கநிலையாளரும் ஜோதிடம் என்பது வானத்தின் ஒரு அடையாள மொழி என்பதையும், அது வாழ்க்கையை ஆணையிடுவதற்கு பதிலாக வாழ்க்கையின் முறைகளை பிரதிபலிக்கிறது என்பதையும் அறிந்து கொள்ள வேண்டும்.",
        "jd_expl": "ஜூலியன் நாள் துல்லியமான சுற்றுப்பாதை கணக்கீடுகளுக்குப் பயன்படுத்தப்படுகிறது, இது ஜூலியன் காலத்தின் தொடக்கத்திலிருந்து நாட்களின் தொடர்ச்சியான எண்ணிக்கையை வழங்குகிறது. அயனாம்சம் (லஹிரி) தென்னிந்திய பாரம்பரியத்தின்படி பக்கவாட்டு துல்லியத்தை உறுதி செய்கிறது, இது விஷுவங்களின் முந்தைய நிலையை கணக்கில் எடுத்துக்கொள்கிறது. இந்த தொழில்நுட்ப விவரங்கள் உங்கள் விளக்கப்படத்தின் கணித துல்லியத்தின் முதுகெலும்பாக அமைகின்றன.",
        "chart_summary_expl": "உங்கள் விளக்கப்படம் கிரக ஆற்றல்களின் தனித்துவமான கலவையை வெளிப்படுத்துகிறது. லக்னம், சந்திரன் மற்றும் சூரியன் உங்கள் ஜோதிட அடையாளத்தின் மூன்று தூண்கள். ஒன்றாக, அவை உங்கள் உடல் வடிவம், உங்கள் மன நிலை மற்றும் உங்கள் ஆன்மாவின் நோக்கத்தை விவரிக்கின்றன. பின்வரும் பிரிவுகளில், உங்கள் ராசி மற்றும் நவாம்ச விளக்கப்படங்களுடன் தொடங்கி, இந்த தாக்கங்களை ஆழமாக ஆராய்வோம்.",
        "section_1_title": "1. பயனர் விவரங்கள்",
        "name": "பெயர்",
        "gender": "பாலினம்",
        "dob": "பிறந்த தேதி",
        "tob": "பிறந்த நேரம்",
        "pob": "பிறந்த இடம்",
        "tz_offset": "நேர மண்டல விலகல்",
        "jd": "ஜூலியன் நாள் (UT)",
        "ayanamsa": "அயனாம்சம்",
        "summary_title": "ஜோதிட-உளவியல் சுருக்கம்",
        "lagna_summary": "லக்னம் (Ascendant) {sign} ராசியில்: இது உங்கள் உடல் மற்றும் மைய சுயத்தை குறிக்கிறது. இது நீங்கள் உலகத்தை அனுபவிக்கும் வடிகட்டியாகும் மற்றும் உங்கள் வாழ்க்கை பாதையின் அடிப்படை கட்டமைப்பை தீர்மானிக்கிறது.",
        "moon_summary": "சந்திரன் {sign} ராசியில் ({nak} நட்சத்திரம்): இது உங்கள் மனம் மற்றும் உணர்ச்சிகளை நிர்வகிக்கிறது. இது உங்கள் ஆழ்மன தேவைகள், உணர்ச்சிபூர்வமான பதில்கள் மற்றும் உங்கள் உள் யதார்த்தத்தை நீங்கள் செயல்படுத்தும் முறையை பிரதிபலிக்கிறது.",
        "sun_summary": "சூரியன் {sign} ராசியில்: இது உங்கள் ஆன்மா மற்றும் மைய அடையாளத்தை குறிக்கிறது. இது உங்கள் விருப்பம், உயிர்ச்சக்தி மற்றும் இந்த வாழ்நாளில் உங்கள் இருப்பின் மைய நோக்கத்தை குறிக்கிறது.",
        "section_2_title": "2. கட்டங்கள்",
        "chart_desc": "தென்னிந்திய முறையில் மேஷத்திலிருந்து (மேலே இடதுபுறம் இரண்டாவது கட்டம்) கடிகார திசையில் ராசிகள் அமைகின்றன. இந்த காட்சி பிரதிநிதித்துவம் கிரக உறவுகள் மற்றும் வீட்டு நிலைகளை ஒரே பார்வையில் அடையாளம் காண உதவுகிறது. வேத கால அட்டவணைகள் பக்கவாட்டு (sidereal) முறையைச் சேர்ந்தவை, அதாவது அவை வானத்தில் உள்ள உண்மையான விண்மீன்களுடன் ஒத்துப்போகின்றன.",
        "rasi_chart": "ராசி கட்டம் (D1)",
        "navamsa_chart": "நவாம்ச கட்டம் (D9)",
        "house_analysis_title": "பாவ பலன்கள்",
        "house_analysis_desc": "ஒவ்வொரு வீடும் உங்கள் உடல் தோற்றம் (1-ம் வீடு) முதல் உங்கள் ஆன்மீக விடுதலை (12-ம் வீடு) வரையிலான ஒரு குறிப்பிட்ட வாழ்க்கைப் பகுதியை குறிக்கிறது. இந்த வீடுகளில் வசிக்கும் கிரகங்கள் அவற்றின் கருப்பொருள்களைச் செயல்படுத்தி தனித்துவமான கர்ம பாடங்களை வெளிச்சத்திற்குக் கொண்டு வருகின்றன.",
        "section_3_title": "3. பிரசன்னம் (ஆருடம்)",
        "prasna_desc": "பிரசன்னம் என்பது வேத ஜோதிடத்தின் ஒரு தனித்துவமான கிளையாகும், இது ஒரு குறிப்பிட்ட தருணம் அல்லது கேள்வியை பகுப்பாய்வு செய்கிறது. ஒரு குறிப்பிட்ட வினவலுக்கு வழிகாட்டுதலை வழங்க இது அந்த தருணத்தின் விண்வெளி ஆற்றலைப் பிடிக்கிறது. கேள்வியின் போது லக்னம் மற்றும் தொடர்புடைய வீட்டு அதிபதிகளை பகுப்பாய்வு என்பதன் மூலம், சாத்தியமான முடிவை நாம் தீர்மானிக்க முடியும்.",
        "prasna_expl": "பிரசன்னம், அல்லது ஆருட ஜோதிடம், அழுத்தமான கேள்விகளுக்கு தெளிவான பதில்களைப் பெறுவதற்கான ஒரு சக்திவாய்ந்த கருவியாகும். ஒட்டுமொத்த வாழ்க்கை முறையை பிரதிநிதித்துவப்படுத்தும் ஜனன ஜாதகத்தைப் போலல்லாமல், பிரசன்ன ஜாதகம் என்பது தற்போதைய பிரபஞ்ச நிலையின் ஒரு ஸ்னாப்ஷாட் ஆகும். இது உங்கள் கேள்வி தொடர்பான உடனடி சாத்தியக்கூறுகளையும் தடைகளையும் வெளிப்படுத்துகிறது. லக்னம் (தருணத்தின் anchor) மற்றும் கார்ய பாவத்தை (கேள்வியுடன் தொடர்புடைய வீடு) பார்ப்பதன் மூலம், ஒரு ஜோதிடர் இந்த முயற்சியின் வெற்றியை அல்லது தோல்வியைத் தீர்மானிக்க முடியும். இந்த பிரிவு இந்த பாரம்பரிய கோட்பாடுகளின் அடிப்படையில் ஒரு அடிப்படை மதிப்பீட்டை வழங்குகிறது.",
        "prasna_lagna_lord": "லக்ன அதிபதி ({lagna_lord}) மற்றும் காரிய அதிபதி ({karya_lord}).",
        "verdict": "தீர்ப்பு",
        "section_4_title": "4. கிரக நிலைகள்",
        "deep_dive_title": "கிரகங்களின் விரிவான ஆய்வு",
        "section_5_title": "5. தசா-புக்தி (வாழ்க்கை காலவரிசை)",
        "dasha_desc": "விம்ஷோத்தரி தசா முறை என்பது கிரக தாக்கங்களின் 120 ஆண்டுகால சுழற்சியை வரைபடமாக்கும் மிகவும் துல்லியமான நேர நுட்பமாகும். உங்கள் வாழ்க்கைப் பாதையின் முதன்மை செல்வாக்கு செலுத்துபவர் யார் என்பதை இது தீர்மானிக்கிறது. ஒவ்வொரு காலமும், அல்லது மகா தசை, கவனம் மற்றும் ஆற்றலில் ஒரு பெரிய மாற்றத்தைக் கொண்டுவருகிறது.",
        "md_period_expl_1": "{md_lord} இன் இந்தக் காலம் உங்கள் ஜாதகத்தில் ஒரு முக்கிய வாழ்க்கைச் சுழற்சியைக் குறிக்கிறது.",
        "md_period_expl_2": "{md_lord} இன் முக்கிய சுழற்சி உங்கள் வாழ்க்கை திசையில் ஒரு மாற்றத்தைக் கொண்டுவருகிறது.",
        "md_period_expl_3": "{md_lord} ஆளும் இந்த கட்டத்தில், நீங்கள் குறிப்பிடத்தக்க வளர்ச்சியை அனுபவிப்பீர்கள்.",
        "md_period_expl_4": "இந்த ஆண்டுகளில் {md_lord} இன் செல்வாக்கு மேலாதிக்க சக்தியாக மாறுகிறது.",
        "ad_expl_1": "{md_lord} பிரதான சுழற்சியின் கீழ் {ad_lord} இன் துணை காலம் {house} வீட்டு கருப்பொருள்களுக்கு ஒரு கவனத்தை கொண்டு வருகிறது. இந்த கட்டம் {color} அதிர்வு மதிப்பெண் {score} மூலம் குறிக்கப்படுகிறது. {ad_lord} ஆளும் பகுதிகளில், குறிப்பாக {sign} ராசியில் நீங்கள் வளர்ச்சிகளைக் காண எதிர்பார்க்கலாம். இது {action} நேரம்.",
        "ad_expl_2": "{md_lord} இன் முக்கிய தசையில், {ad_lord} இன் புத்தி {house}-ம் வீட்டின் ஆற்றல்களைச் செயல்படுத்துகிறது. {color} மதிப்பெண் {score} உடன், இந்தக் காலம் {sign} தொடர்பான விஷயங்களை முன்னிலைப்படுத்துகிறது. இந்த கட்டத்தில் {action} அறிவுறுத்தப்படுகிறது.",
        "ad_expl_3": "{md_lord} தனது முக்கிய செல்வாக்கைத் தொடரும்போது, {ad_lord} ஒரு துணை அதிபதியாக {house}-ம் வீட்டை வலியுறுத்துகிறார். {color} அதிர்வு ({score}) {sign} தொடர்பான செயல்பாடுகள் மைய இடத்தைப் பிடிக்கும் என்று அறிவுறுத்துகிறது. {action}-ல் கவனம் செலுத்துங்கள்.",
        "ad_expl_4": "{md_lord} மற்றும் {ad_lord} இடையிலான தொடர்பு {house}-ம் வீட்டின் கருப்பொருள்களை முன்னணியில் கொண்டு வருகிறது. இந்தக் காலம் {score} என்ற {color} அதிர்வுத் தன்மையைக் கொண்டுள்ளது. {sign} வழியாக உங்கள் பயணம் {action}-ஐக் கோருகிறது.",
        "ad_action": "செயல்பட வேண்டிய",
        "ad_careful_observation": "கவனமாக கவனிக்க வேண்டிய",
        "dasha_reason_template": "{md_lord} {md_deg}-ல் ({md_house}H) - {ad_lord} {ad_deg}-ல் ({ad_house}H) தாக்கம்.",
        "pd_reason_template_1": "{pd_lord}-ன் அந்தர காலம் அன்றாட நிகழ்வுகளில் ஒரு ஊக்கியாக செயல்படுகிறது.",
        "pd_reason_template_2": "{pd_lord}-ன் सूक्ष्म அந்தரம் உங்கள் அன்றாட அனுபவங்களைப் பாதிக்கிறது.",
        "pd_reason_template_3": "{pd_lord} இந்த குறுகிய காலத்தை ஆளுவதால், சிறிய மாற்றங்களை எதிர்பார்க்கலாம்.",
        "pd_reason_template_4": "{pd_lord}-ன் நுண்ணிய தாக்கம் ஆற்றலில் நுட்பமான மாற்றங்களைக் காட்டுகிறது.",
        "section_6_title": "6. 7 சார காரகங்கள்",
        "chara_desc": "7 சார காரகங்கள் என்பது கிரகங்களின் பாகைகளின் அடிப்படையில் ஆன்மா நிலை காரகங்கள் ஆகும். அவை உங்கள் ஆன்மாவின் பயணம் மற்றும் கர்ம பாடங்களின் பல்வேறு அம்சங்களைக் குறிக்கின்றன.",
        "section_7_title": "7. ஸ்திர காரகங்கள்",
        "sthira_desc": "ஸ்திர காரகங்கள் என்பவை உங்கள் வாழ்க்கையில் பெற்றோர், உடன்பிறந்தவர்கள் மற்றும் அறிவு போன்ற நிலையான பாத்திரங்கள் மற்றும் முன்மாதிரி ஆற்றல்களைக் குறிக்கும் நிலையான காரகங்கள் ஆகும்.",
        "section_8_title": "8. செயல்பாட்டு பாத்திரங்கள்",
        "functional_desc": "செயல்பாட்டு பாத்திரங்கள் உங்கள் குறிப்பிட்ட லக்னத்தால் தீர்மானிக்கப்படுகின்றன. அவை யோககாரகர்களாக, மாரகர்களாக அல்லது பாதகர்களாக செயல்படும் கிரகங்களை அடையாளம் காண்கின்றன.",
        "section_9_title": "9. பாவ காரகங்கள்",
        "bhava_desc": "பாவ காரகங்கள் என்பது 12 வீடுகளின் இயற்கை காரகங்கள் ஆகும். இந்த பகுதி உங்கள் குறிப்பிட்ட ஜாதகத்தில் இந்த இயற்கை காரகங்கள் எவ்வாறு அமைந்துள்ளன என்பதை பகுப்பாய்வு செய்கிறது.",
        "section_10_title": "10. கர்ம மற்றும் ஆழ்மன இயக்கிகள்",
        "karmic_desc": "இந்தப் பகுதி ராகு/கேது அச்சு, ஆத்மகாரகர் மற்றும் 8 மற்றும் 12-ம் வீடுகள் உள்ளிட்ட ஆழமான கர்ம தாக்கங்களை ஆராய்கிறது.",
        "section_11_title": "11. வாழ்க்கை பகுதி கணிப்புகள்",
        "life_desc": "உங்கள் கிரக சுழற்சிகளின் அடிப்படையில் அடுத்த 15 ஆண்டுகளுக்கு தொழில், வணிகம், காதல் மற்றும் ஆன்மீகம் போன்ற பல்வேறு வாழ்க்கை பகுதிகளுக்கான விரிவான கணிப்பு.",
        "appendix_title": "பின்னிணைப்பு: கலைச்சொற்கள் மற்றும் முறை",
        "appendix_desc": "சுவிஸ் எபிமெரிஸ் அடிப்படையில் கணக்கீடுகள் உள்ளன. தசா கணக்கீடுகளுக்கு 365.2425 நாட்கள் கொண்ட ஆண்டு பயன்படுத்தப்படுகிறது. இந்த அறிக்கை முழு ராசி வீட்டு முறையைப் பயன்படுத்துகிறது.",
        "how_to_read_title": "இந்த அறிக்கையை எவ்வாறு படிப்பது",
        "how_to_read_desc": "உங்கள் தனிப்பட்ட பிரபஞ்ச வழிகாட்டிக்கு வரவேற்கிறோம். இந்த அறிக்கை தொடக்கநிலையாளர்களுக்காக வடிவமைக்கப்பட்டுள்ளது. ஒவ்வொரு பிரிவும் ஒரு அறிமுகத்துடன் தொடங்குகிறது, அதைத் தொடர்ந்து உங்கள் ஜாதகத்திற்கான பகுப்பாய்வு இருக்கும். நிகழ்வுகளின் நேரத்தைப் புரிந்துகொள்ள 'அதிர்வு மதிப்பெண்' (பச்சை/ஆம்பர்/சிவப்பு) பார்க்கவும்.",
        "glossary_title": "கலைச்சொற்கள்",
        "current": "(தற்போதைய)",
        "vibrational_score": "அதிர்வு மதிப்பெண்",
        "reason": "காரணம்",
        "house_label": "வீடு",
        "nakshatra_label": "நட்சத்திரம்",
        "pada_label": "பாதம்",
        "degree_label": "பாகை",
        "rasi_label": "ராசி",
        "rasi_lord_label": "ராசி அதிபதி",
        "nak_lord_label": "நட்சத். அதிபதி",
        "retro_label": "வக்ரம்",
        "dignity_label": "நிலை",
        "yes": "ஆம்",
        "no": "இல்லை",
        "mahadasha": "மகா தசை",
        "antardasha": "புக்தி",
        "dates": "தேதிகள்",
        "pratyantardasha": "அந்தரம்",
        "occupied_by": "இந்த வீட்டில் இருப்பவர்கள்",
        "planet": "கிரகம்",
        "male": "ஆண்",
        "female": "பெண்",
        "fact_label": "உண்மை (FACT):",
        "seen_by_label": "பார்க்கப்படுகிறது (SEEN BY):",
        "meaning_label": "பொருள் (MEANING):",
        "timing_label": "காலம் (TIMING):",
        "practice_label": "பயிற்சி (PRACTICE):",
        "Career": "தொழில்",
        "Business": "வணிகம்",
        "Love": "காதல்",
        "Family": "குடும்பம்",
        "Travel": "பயணம்",
        "Spiritual": "ஆன்மீகம்",
        "arudha_lagna": "ஆருட லக்னம்",
        "gulika": "குளிகன்",
        "arudha_desc": "உங்கள் ஆருட லக்னம் {sign} ராசியில் விழுகிறது. இது உலகத்தாரால் நீங்கள் எவ்வாறு பார்க்கப்படுகிறீர்கள் என்பதைக் குறிக்கிறது.",
        "gulika_desc": "குளிகன் {sign} ராசியில் அமர்ந்துள்ளார். இது ஆழ்மனத் தூண்டுதல்கள் மற்றும் கர்ம வினைகளைக் குறிக்கிறது.",
        "sv_p1_1": "{p_str} கிரகமானது",
        "sv_p1_2": "{p_str}-ஐப் பொறுத்தவரை",
        "sv_p1_3": "ஜாதகத்தில் {p_str}",
        "sv_p1_4": "உங்கள் {p_str}",
        "sv_p1_5": "{p_str} கிரகம்",
        "sv_p1_6": "உங்கள் விளக்கப்படத்தில், {p_str}",
        "sv_p1_7": "{p_str}-ன் கிரக நிலை",
        "sv_p1_8": "{p_str}-ன் செல்வாக்கைக் கருத்தில் கொண்டால்,",
        "sv_p1_9": "{p_str}-ன் நிலையை ஆராய்ந்தால்,",
        "sv_p1_10": "பிரபஞ்ச அமைப்பில், {p_str}",
        "sv_p2_1": "{s_str} ராசியில்",
        "sv_p2_2": "{s_str}-ல்",
        "sv_p2_3": "{s_str} என்று சொல்லப்படும் ராசியில்",
        "sv_p2_4": "{s_str} எனும் இடத்தில்",
        "sv_p2_5": "{s_str} ராசி மண்டலத்தில்",
        "sv_p2_6": "{s_str} ராசி கட்டத்தில்",
        "sv_p2_7": "{s_str} பாவத்தில்",
        "sv_p2_8": "{s_str} ராசி பகுதியில்",
        "sv_p2_9": "{s_str}-ல் நிலைபெற்று",
        "sv_p2_10": "{s_str} ராசியின் ஆதிக்கத்தில்",
        "sv_p3_1": "{degree} பாகையில்",
        "sv_p3_2": "சரியாக {degree} பாகையில்",
        "sv_p3_3": "{degree} பாகை அளவில்",
        "sv_p3_4": "{degree} பாகை நீளத்தில்",
        "sv_p3_5": "{degree} எனும் பாகையில்",
        "sv_p3_6": "குறிப்பாக {degree} பாகை புள்ளியில்,",
        "sv_p3_7": "{degree} பாகையைத் துல்லியமாக எட்டி,",
        "sv_p4_1": "{house}-ம் வீட்டில் உள்ளது.",
        "sv_p4_2": "உங்கள் {house}-ம் பாவத்தில் அமர்ந்துள்ளது.",
        "sv_p4_3": "{house}-ம் இடத்தைப் பிடித்துள்ளது.",
        "sv_p4_4": "{house}-ம் வீட்டில் நிலை கொண்டுள்ளது.",
        "sv_p4_5": "{house}-ம் வீட்டில் அமையப் பெற்றுள்ளது.",
        "sv_p4_6": "{house}-ம் வீட்டின் கருப்பொருள்களை நிர்வகிக்கிறது.",
        "sv_p4_7": "{house}-ம் பாவப் பகுதியை பாதிக்கிறது.",
        "sv_p5_1": "இது {nakshatra_name} நட்சத்திரத்தில்",
        "sv_p5_2": "{nakshatra_name} நட்சத்திரம்",
        "sv_p5_3": "நட்சத்திரம் {nakshatra_name}-ல்",
        "sv_p5_4": "{nakshatra_name} எனும் நட்சத்திரத்தில்",
        "sv_p5_5": "{nakshatra_name} நட்சத்திர மண்டலத்தில்",
        "sv_p6_1": "({pada}-ம் பாதம்),",
        "sv_p6_2": "{pada}-ம் பாதத்தில்,",
        "sv_p6_3": "பாதம் {pada}-ல்,",
        "sv_p6_4": "{pada}-ம் பாத நிலையில்,",
        "sv_p7_retro": "வக்ர கதியில் உள்ளது",
        "sv_p7_direct": "நேர் கதியில் உள்ளது",
        "sv_p8_1": "மற்றும் {dignity} நிலையில் உள்ளது.",
        "sv_p8_2": "அதன் நிலை {dignity} ஆகும்.",
        "sv_p8_3": "{dignity} பலத்துடன் உள்ளது.",
        "sv_p8_4": "{dignity} எனும் நிலையில் அமர்ந்துள்ளது.",
        "aspect_indep_p1_1": "இது",
        "aspect_indep_p1_2": "இந்த நிலை",
        "aspect_indep_p1_3": "இந்த கிரக அமைப்பு",
        "aspect_indep_p2_1": "தனித்துவமாக",
        "aspect_indep_p2_2": "சுயாதீனமாக",
        "aspect_indep_p2_3": "தனித்து",
        "aspect_indep_p3_1": "செயல்படுகிறது",
        "aspect_indep_p3_2": "இயங்குகிறது",
        "aspect_indep_p3_3": "வேலை செய்கிறது",
        "aspect_indep_p4_1": "ஏனெனில்",
        "aspect_indep_p4_2": "அதனால்",
        "aspect_indep_p4_3": "இதன் காரணமாக",
        "aspect_indep_p5_1": "இதன் மீது வேறு கிரக பார்வை இல்லை.",
        "aspect_indep_p5_2": "இதற்கு கிரக பார்வைகள் இல்லை.",
        "aspect_indep_p5_3": "வேறு கிரகங்களின் பார்வை இதற்கு இல்லை.",
        "aspect_infl_p1_1": "இது",
        "aspect_infl_p1_2": "இந்த நிலை",
        "aspect_infl_p1_3": "இந்த இடம்",
        "aspect_infl_p2_1": "ஆகியவற்றால் பார்க்கப்படுகிறது.",
        "aspect_infl_p2_2": "ஆகியவற்றின் பார்வையைப் பெறுகிறது.",
        "aspect_infl_p2_3": "ஆகியவற்றின் கதிர்களைப் பெறுகிறது.",
        "aspect_infl_p3_1": "இது",
        "aspect_infl_p3_2": "இந்தத் தாக்கம்",
        "aspect_infl_p3_3": "இந்த இணைப்பு",
        "aspect_infl_p4_1": "பலன்களை",
        "aspect_infl_p4_2": "பலன்களின் தன்மையை",
        "aspect_infl_p4_3": "வாழழ்க்கை நிகழ்வுகளை",
        "aspect_infl_p5_1": "மாற்றுகிறது.",
        "aspect_infl_p5_2": "குறிப்பிடத்தக்க வகையில் பாதிக்கிறது.",
        "aspect_infl_p5_3": "வடிவமைக்கிறது.",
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
    svg += '<line x1="100" y1="0" x2="100" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="200" y1="0" x2="200" y2="100" stroke="black" stroke-width="1"/>'
    svg += '<line x1="200" y1="300" x2="200" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="300" y1="0" x2="300" y2="400" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="100" x2="400" y2="100" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="200" x2="100" y2="200" stroke="black" stroke-width="1"/>'
    svg += '<line x1="300" y1="200" x2="400" y2="200" stroke="black" stroke-width="1"/>'
    svg += '<line x1="0" y1="300" x2="400" y2="300" stroke="black" stroke-width="1"/>'
    boxes = {12: (0, 0), 1: (100, 0), 2: (200, 0), 3: (300, 0), 11: (0, 100), 4: (300, 100), 10: (0, 200), 5: (300, 200), 9: (0, 300), 8: (100, 300), 7: (200, 300), 6: (300, 300)}
    sign_occupants = {i: [] for i in range(1, 13)}
    
    p_name_map = EN_PLANETS if lang == "en" else TA_PLANETS
    def short_p(p):
        full = p_name_map.get(p, str(p))
        return full[:2]

    if not is_navamsa:
        asc_sign = chart.ascendant.rasi_num
        sign_occupants[asc_sign].append((short_p(PlanetName.ASCENDANT), format_deg(chart.ascendant.degree_in_rasi), chart.ascendant.nakshatra.nakshatra_name[:3]))
        for p_name, p_data in chart.planets.items():
            sign_occupants[p_data.rasi_num].append((short_p(p_name), format_deg(p_data.degree_in_rasi), p_data.nakshatra.nakshatra_name[:3]))
    else:
        asc_d9 = chart.ascendant.navamsa_rasi_num
        sign_occupants[asc_d9].append((short_p(PlanetName.ASCENDANT), format_deg(chart.ascendant.degree_in_rasi), chart.ascendant.nakshatra.nakshatra_name[:3]))
        for p_name, p_data in chart.planets.items():
            sign_occupants[p_data.navamsa_rasi_num].append((short_p(p_name), format_deg(p_data.degree_in_rasi), p_data.nakshatra.nakshatra_name[:3]))
            
    for sign_num, (x, y) in boxes.items():
        sign_label = EN_SIGNS[sign_num-1] if lang == "en" else TA_SIGNS[sign_num-1]
        svg += f'<text x="{x+5}" y="{y+15}" font-size="10" font-family="Noto Sans Tamil" fill="#888">{sign_label}</text>'
        occupants = sign_occupants[sign_num]
        text_y = y + 35
        for occ, deg, nak in occupants:
            label = f"{occ} {deg} {nak}".strip()
            svg += f'<text x="{x+5}" y="{text_y}" font-size="12" font-family="Noto Sans Tamil" font-weight="bold">{label}</text>'
            text_y += 15
    svg += '</svg></div>'
    return svg

def get_house_meaning(h, lang):
    meanings = {
        1: ("Self, body, personality, physical appearance, and general health.", "சுயம், உடல், ஆளுமை, உடல் தோற்றம் மற்றும் பொதுவான ஆரோக்கியம்."),
        2: ("Wealth, family, speech, food, and moveable assets.", "செல்வம், குடும்பம், பேச்சு, உணவு மற்றும் அசையும் சொத்துக்கள்."),
        3: ("Courage, siblings, communication, short travels, and skills.", "தைரியம், உடன்பிறந்தவர்கள், தொடர்பு, குறுகிய பயணங்கள் மற்றும் திறன்கள்."),
        4: ("Mother, home, happiness, education, and land/vehicles.", "தாய், வீடு, மகிழ்ச்சி, கல்வி மற்றும் நிலம்/வாகனங்கள்."),
        5: ("Children, creativity, romance, intelligence, and past life merits.", "குழந்தைகள், படைப்பாற்றல், காதல், புத்திசாலித்தனம் மற்றும் பூர்வ புண்ணியம்."),
        6: ("Debt, enemies, diseases, service, and daily routine.", "கடன், எதிரிகள், வியாதிகள், சேவை மற்றும் அன்றாட வழக்கம்."),
        7: ("Partnership, marriage, public relations, and business associates.", "கூட்டுறவு, திருமணம், மக்கள் தொடர்பு மற்றும் வணிக கூட்டாளிகள்."),
        8: ("Longevity, transformation, shared resources, and hidden secrets.", "ஆயுள், மாற்றம், பகிரப்பட்ட வளங்கள் மற்றும் மறைக்கப்பட்ட ரகசியங்கள்."),
        9: ("Fortune, father, higher education, long travels, and dharma.", "பாக்கியம், தந்தை, உயர்கல்வி, நீண்ட பயணங்கள் மற்றும் தர்மம்."),
        10: ("Career, social status, fame, achievements, and karma.", "தொழில், சமூக அந்தஸ்து, புகழ், சாதனைகள் மற்றும் கர்மா."),
        11: ("Gains, elder siblings, social circle, and fulfillment of desires.", "லாபம், மூத்த உடன்பிறந்தவர்கள், சமூக வட்டம் மற்றும் விருப்பங்கள் நிறைவேறுதல்."),
        12: ("Losses, isolation, spiritual liberation, and foreign lands.", "விரயங்கள், தனிமை, ஆன்மீக விடுதலை மற்றும் வெளிநாடுகள்.")
    }
    return meanings[h][0] if lang == "en" else meanings[h][1]

def build_html_report(chart: ChartData, lang: str = "en", bd: BirthData = None) -> str:
    def get_ad_expl(md_lord, ad_lord, house, color, score, sign, action, v_seed):
        import hashlib
        p1_en = ["The sub-period of {ad_lord}", "During the main cycle of {md_lord}", "As {md_lord} continues its major influence", "The interaction between {md_lord} and {ad_lord}", "In this phase, {ad_lord}", "With {md_lord} as the primary force, {ad_lord}", "Exploring the sub-cycle of {ad_lord}", "Under the domain of {md_lord}, {ad_lord}", "The transit of {ad_lord} during {md_lord} MD", "Focusing on {ad_lord} within the {md_lord} era", "The planetary alignment of {ad_lord}", "As {ad_lord} takes its turn as sub-lord", "Witnessing the influence of {ad_lord}", "During the regime of {md_lord}, {ad_lord}", "The cosmic dance of {md_lord} and {ad_lord}", "As the {md_lord} cycle progresses, {ad_lord}"]
        p2_en = ["under the main cycle of {md_lord}", "the minor period of {ad_lord}", "{ad_lord} steps in as a sub-lord", "brings {ad_lord}'s energy", "the sub-influence of {ad_lord}", "the secondary phase of {ad_lord}", "activates {ad_lord}'s potential", "unfolds the story of {ad_lord}", "channels through {ad_lord}'s lens", "operates under {md_lord}'s guidance", "manifests as {ad_lord}'s vibration", "continues with {ad_lord}'s sub-phase", "presents {ad_lord}'s karmic lessons", "introduces the themes of {ad_lord}", "highlights {ad_lord}'s specific traits", "engages the power of {ad_lord}"]
        p3_en = ["brings a focus to House {house} themes.", "activates the energies of House {house}.", "emphasizes House {house}.", "highlights House {house} matters.", "stimulates the {house} House sector.", "governs the events in House {house}.", "illuminates the {house} House area.", "channels through House {house}.", "stirs the matters of the {house} House.", "vibrates within your {house} House.", "impacts the life areas of House {house}.", "focuses on the {house} House dynamics.", "touches upon House {house} significations.", "resonates with the {house} House energy.", "brings clarity to the {house} House.", "unpacks the potential of House {house}."]
        p4_en = ["This phase is marked by a {color} vibrational score of {score}.", "With a {color} score of {score}, this time period is unique.", "The {color} vibration ({score}) suggests a specific tone.", "This period carries a {color} vibrational tone of {score}.", "At a {score} vibrational level ({color}), things unfold.", "Your score of {score} ({color}) defines this window.", "Analysis shows a {color} score ({score}).", "The vibrational quality is {color} ({score}).", "A frequency of {score} ({color}) is currently active.", "The energetic rating for this time is {score} ({color}).", "Cosmic resonance is {color} at level {score}.", "The phase is scored {score} on the {color} scale.", "We observe a {color} vibrational influence ({score}).", "The time period vibrates at {score} ({color}).", "A {color} frequency with score {score} is present.", "The {color} nature is reflected in score {score}."]
        p5_en = ["You should expect to see developments in areas governed by {ad_lord}, specifically in {sign}.", "This time highlights {sign} matters under {ad_lord}'s domain.", "{ad_lord} will manifest its qualities within {sign}.", "Your journey through {sign} is influenced by {ad_lord}.", "Expect {ad_lord} to bring changes in the {sign} sign.", "Focus will shift towards {sign} activities.", "{sign} becomes a significant area for {ad_lord}.", "The placement in {sign} matters for {ad_lord}.", "Themes of {sign} are activated by {ad_lord}.", "{ad_lord}'s presence in {sign} is key.", "Look for {ad_lord}'s impact in {sign}.", "The sign of {sign} hosts {ad_lord}'s influence.", "{ad_lord} works through the sign of {sign}.", "Events in {sign} are linked to {ad_lord}.", "The energy of {ad_lord} flows into {sign}.", "Signs of growth appear in {sign} via {ad_lord}."]
        p6_en = ["It is a time for {action}.", "{action} is advised during this phase.", "Focus on {action} for the best results.", "Your journey will require {action}.", "The path ahead suggests {action}.", "Wisdom calls for {action} now.", "Embrace {action} during these months.", "Prioritize {action} for your growth.", "Consider {action} as a primary strategy.", "Adopt {action} to align with these stars.", "The current advice is to practice {action}.", "Maintain {action} throughout this period.", "Successful outcomes require {action}.", "A focus on {action} will be beneficial.", "Guidance for this time suggests {action}.", "Align your efforts with {action}."]

        p1_ta = ["{md_lord} பிரதான சுழற்சியின் கீழ் {ad_lord} இன் துணை காலம்", "{md_lord} இன் முக்கிய தசையில், {ad_lord} இன் புத்தி", "{md_lord} தனது முக்கிய செல்வாக்கைத் தொடரும்போது, {ad_lord}", "{md_lord} மற்றும் {ad_lord} இடையிலான தொடர்பு", "இந்தக் கட்டத்தில், {ad_lord}", "{md_lord} ஆதிக்கம் செலுத்தும் இந்த நேரத்தில், {ad_lord}", "{ad_lord}-ன் உட்பிரிவை ஆராயும்போது", "{md_lord} ஆட்சிக் காலத்தில் {ad_lord}", "{md_lord} மகா தசையில் {ad_lord} புக்தி", "{md_lord} காலத்தில் {ad_lord}-ன் பங்களிப்பு", "{ad_lord} கிரகம் {md_lord}-ன் கீழ் வரும்போது", "{md_lord} மற்றும் {ad_lord} இணைந்த காலம்", "{ad_lord} துணை அதிபதியாக இருக்கும்போது", "{md_lord} ஆட்சியின் கீழ் {ad_lord}", "{md_lord} மற்றும் {ad_lord} கிரகங்களின் வரிசை", "{md_lord} மகா தசை நடக்கும்போது {ad_lord}"]
        p2_ta = ["{house}-ம் வீட்டு கருப்பொருள்களுக்கு ஒரு கவனத்தை கொண்டு வருகிறது.", "{house}-ம் வீட்டின் ஆற்றல்களைச் செயல்படுத்துகிறது.", "{house}-ம் வீட்டை வலியுறுத்துகிறது.", "{house}-ம் வீட்டின் கருப்பொருள்களை முன்னணியில் கொண்டு வருகிறது.", "{house}-ம் பாவத்தை தூண்டுகிறது.", "{house}-ம் இடத்தின் பலன்களை வழங்குகிறது.", "{house}-ம் வீட்டின் சக்தியை வெளிப்படுத்துகிறது.", "{house}-ம் பாவத்தின் நிகழ்வுகளை ஆள்கிறது.", "{house}-ம் வீட்டின் விஷயங்களை முன்னிலைப்படுத்துகிறது.", "{house}-ம் பாவம் தொடர்பான மாற்றங்களை ஏற்படுத்துகிறது.", "{house}-ம் வீட்டின் அதிர்வுகளைத் தூண்டுகிறது.", "{house}-ம் இடத்தின் செயல்பாடுகளைக் காட்டுகிறது.", "{house}-ம் வீட்டு பலன்களை வழங்குகிறது.", "{house}-ம் பாவத்தில் தாக்கத்தை ஏற்படுத்துகிறது.", "{house}-ம் வீட்டின் சக்தியைத் திரட்டுகிறது.", "{house}-ம் பாவத்தின் கருப்பொருள்களை விளக்குகிறது."]
        p3_ta = ["இந்த கட்டம் {color} அதிர்வு மதிப்பெண் {score} மூலம் குறிக்கப்படுகிறது.", "{color} மதிப்பெண் {score} உடன், இந்தக் காலம் தனித்துவமானது.", "{color} அதிர்வு ({score}) ஒரு குறிப்பிட்ட தன்மையை அறிவுறுத்துகிறது.", "இந்தக் காலம் {score} என்ற {color} அதிர்வுத் தன்மையைக் கொண்டுள்ளது.", "{score} என்ற {color} அதிர்வு நிலையில் நிகழ்வுகள் நடக்கும்.", "உங்கள் {score} ({color}) மதிப்பெண் இந்தக் காலத்தை வரையறுக்கிறது.", "ஆய்வு {color} மதிப்பெண் ({score}) காட்டுகிறது.", "அதிர்வு தரம் {color} ({score}) ஆகும்.", "இந்தக் காலம் {color} நிலையில் {score} மதிப்பெண் பெறுகிறது.", "{score} என்ற {color} அதிர்வு நிலை இப்போது உள்ளது.", "தற்போதைய அதிர்வு {color} ({score}) ஆகும்.", "இந்தக் கட்டம் {color} மற்றும் {score} மதிப்பெண்ணைக் கொண்டது.", "{score} என்ற {color} அதிர்வு அளவு செயல்படுகிறது.", "அதிர்வு மதிப்பெண் {score} ({color}) என உள்ளது.", "இந்தக் காலத்தின் அதிர்வு {color} ({score}) ஆகும்.", "கணிப்பு {color} ({score}) அதிர்வைக் காட்டுகிறது."]
        p4_ta = ["{ad_lord} ஆளும் பகுதிகளில், குறிப்பாக {sign} ராசியில் நீங்கள் வளர்ச்சிகளைக் காண எதிர்பார்க்கலாம்.", "இந்தக் காலம் {sign} தொடர்பான விஷயங்களை முன்னிலைப்படுத்துகிறது.", "{ad_lord} தனது குணங்களை {sign}-ல் வெளிப்படுத்துவார்.", "{sign} வழியாக உங்கள் பயணம் {ad_lord}-ஆல் பாதிக்கப்படுகிறது.", "{ad_lord} {sign} ராசியில் மாற்றங்களைக் கொண்டுவருவார்.", "கவனம் {sign} செயல்பாடுகளை நோக்கித் திரும்பும்.", "{ad_lord}-க்கு {sign} ஒரு முக்கியமான பகுதியாக மாறுகிறது.", "{sign}-ல் உள்ள நிலை {ad_lord}-க்கு முக்கியமானது.", "{sign} ராசி {ad_lord}-ன் செல்வாக்கைப் பெறுகிறது.", "{ad_lord} {sign} பகுதியில் தனது சக்தியைச் செலுத்துகிறார்.", "{sign} தொடர்பான நிகழ்வுகள் {ad_lord}-ஆல் தூண்டப்படுகின்றன.", "{sign} ராசியில் {ad_lord}-ன் இருப்பு உணரப்படும்.", "{ad_lord} {sign} வழியாகச் செயல்படுகிறார்.", "{sign} பகுதியில் {ad_lord}-ன் தாக்கம் இருக்கும்.", "{ad_lord} {sign} ராசியின் பலன்களை வழங்குகிறார்.", "{sign} மண்டலத்தில் {ad_lord}-ன் ஆற்றல் பாய்கிறது."]
        p5_ta = ["இது {action} நேரம்.", "இந்த கட்டத்தில் {action} அறிவுறுத்தப்படுகிறது.", "{action}-ல் கவனம் செலுத்துங்கள்.", "உங்கள் பயணம் {action}-ஐக் கோருகிறது.", "முன்னால் உள்ள பாதை {action}-ஐக் காட்டுகிறது.", "இப்போது {action} அவசியமாகிறது.", "இந்த மாதங்களில் {action}-ஐ ஏற்றுக்கொள்ளுங்கள்.", "உங்கள் வளர்ச்சிக்கு {action}-க்கு முன்னுரிமை கொடுங்கள்.", "{action}-ஐ ஒரு முக்கிய உத்தியாகக் கொள்ளுங்கள்.", "நட்சத்திரங்களுடன் ஒத்துப்போக {action}-ஐ மேற்கொள்ளுங்கள்.", "தற்போதைய ஆலோசனை {action} ஆகும்.", "இந்தக் காலம் முழுவதும் {action}-ஐத் தொடருங்கள்.", "வெற்றிக்கு {action} தேவைப்படுகிறது.", "{action}-ல் கவனம் செலுத்துவது பயனுள்ளதாக இருக்கும்.", "இந்த நேரத்திற்கான வழிகாட்டுதல் {action} ஆகும்.", "உங்கள் முயற்சிகளை {action}-உடன் இணைக்கவும்."]

        h = hashlib.md5(f"{md_lord}{ad_lord}{v_seed}".encode()).digest()
        idx = [h[i] % 16 for i in range(6)]
        
        if lang == "en":
            res = [p1_en[idx[0]], p2_en[idx[1]], p3_en[idx[2]], p4_en[idx[3]], p5_en[idx[4]], p6_en[idx[5]]]
        else:
            res = [p1_ta[idx[0]], p2_ta[idx[1]], p3_ta[idx[2]], p4_ta[idx[3]], p5_ta[idx[4]]]
        return " ".join(res).format(md_lord=md_lord, ad_lord=ad_lord, house=house, color=color, score=score, sign=sign, action=action)

    engine = RuleEngine()
    narratives = engine.get_narrative(chart, lang)
    kb = {n["rule_id"]: n["text"] for n in narratives}
    def get_kb(rule_id, default=""): return kb.get(rule_id, default)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    font_path_tamil = os.path.join(base_dir, "fonts", "NotoSansTamil", "NotoSansTamil-Regular.ttf")
    font_path_inter = os.path.join(base_dir, "fonts", "Inter", "Inter-Regular.woff2")
    
    tamil_b64 = get_font_base64(font_path_tamil)
    
    P_NAME = EN_PLANETS if lang == "en" else TA_PLANETS
    S_NAME = EN_SIGNS if lang == "en" else TA_SIGNS
    N_NAME = EN_NAKSHATRAS if lang == "en" else TA_NAKSHATRAS
    T = TRANSLATIONS[lang]
    D_NAME = EN_DIGNITIES if lang == "en" else TA_DIGNITIES

    def pl(p):
        if p is None: return ""
        if isinstance(p, PlanetName): return P_NAME.get(p, p.value)
        if isinstance(p, str):
            if p.startswith("PlanetName."): 
                p_name_key = p.replace("PlanetName.", "")
                try: p_enum = PlanetName[p_name_key]; return P_NAME.get(p_enum, p_name_key)
                except KeyError: return p_name_key
            if p in EN_NAKSHATRAS and lang == "ta":
                return TA_NAKSHATRAS[EN_NAKSHATRAS.index(p)]
            if p.lower() == "male": return T['male']
            if p.lower() == "female": return T['female']
            return p
        return str(p)
        
    def sn(s): return S_NAME[s-1] if isinstance(s, int) else str(s)
    
    def calc_dignity(planet_pos):
        if planet_pos.name in [PlanetName.RAHU, PlanetName.KETU]: return D_NAME["Neutral"]
        lord_name = RASI_LORDS[planet_pos.rasi]
        if planet_pos.name == lord_name:
            d = get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, "Neutral")
            return D_NAME.get(d, d)
        lord_pos = chart.planets[lord_name]
        nat = NAISARGIKA_MAITRI[planet_pos.name][lord_name]
        tat = get_tatkalika_maitri(planet_pos.rasi_num, lord_pos.rasi_num)
        pan = get_panchadha_maitri(nat, tat)
        d = get_dignity(planet_pos.name, planet_pos.rasi, planet_pos.degree_in_rasi, pan)
        return D_NAME.get(d, d)

    def get_sentence_variation(p_name, house, rasi_num, degree, nakshatra_name, pada, retro, dignity, v_seed):
        p_str = pl(p_name); s_str = sn(rasi_num)
        
        prefix = "sv_"
        
        v_parts = [
            [T[f"{prefix}p1_{i}"] for i in range(1, 11)],
            [T[f"{prefix}p2_{i}"] for i in range(1, 11)],
            [T[f"{prefix}p3_{i}"] for i in range(1, 8)],
            [T[f"{prefix}p4_{i}"] for i in range(1, 8)],
            [T[f"{prefix}p5_{i}"] for i in range(1, 6)],
            [T[f"{prefix}p6_{i}"] for i in range(1, 5)],
            [T[f"{prefix}p7_retro"] if retro == 'retrograde' else T[f"{prefix}p7_direct"]],
            [T[f"{prefix}p8_{i}"] for i in range(1, 5)]
        ]
        
        res = []
        for i, opt in enumerate(v_parts):
            if isinstance(opt, list):
                res.append(opt[(v_seed + i * 31) % len(opt)])
            else:
                res.append(opt)
                
        return " ".join(res).format(p_str=p_str, s_str=s_str, degree=degree, house=house, nakshatra_name=nakshatra_name, pada=pada, dignity=dignity)

    def get_aspect_variation(aspects, v_seed):
        prefix = "aspect_indep_" if not aspects else "aspect_infl_"
        
        if not aspects:
            parts = [
                [T[f"{prefix}p1_{i}"] for i in range(1, 4)],
                [T[f"{prefix}p2_{i}"] for i in range(1, 4)],
                [T[f"{prefix}p3_{i}"] for i in range(1, 4)],
                [T[f"{prefix}p4_{i}"] for i in range(1, 4)],
                [T[f"{prefix}p5_{i}"] for i in range(1, 4)]
            ]
            return " ".join([p[(v_seed + i * 37) % len(p)] for i, p in enumerate(parts)])
        
        joined = ", ".join(aspects)
        parts = [
            [T[f"{prefix}p1_{i}"] for i in range(1, 4)],
            [joined],
            [T[f"{prefix}p2_{i}"] for i in range(1, 4)],
            [T[f"{prefix}p3_{i}"] for i in range(1, 4)],
            [T[f"{prefix}p4_{i}"] for i in range(1, 4)],
            [T[f"{prefix}p5_{i}"] for i in range(1, 4)]
        ]
        if lang == "en":
             parts[1] = [joined + "."]
             
        return " ".join([p[(v_seed + i * 41) % len(p)] if isinstance(p, list) else p[0] for i, p in enumerate(parts)])

    def build_paragraph(p_name, kb_prefix, section_idx):
        p_data = chart.planets.get(p_name)
        if not p_data: return ""
        house = get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num)
        retro = "retrograde" if getattr(p_data, 'is_retrograde', False) else "direct"
        degree = format_deg(p_data.degree_in_rasi)
        v_seed = sum(ord(c) * (i+1) for i, c in enumerate(kb_prefix + str(p_name))) + section_idx
        
        fact_text = get_sentence_variation(p_name, house, p_data.rasi_num, degree, pl(p_data.nakshatra.nakshatra_name), p_data.nakshatra.pada, retro, calc_dignity(p_data), v_seed)
        aspects = []
        for a_name, a_data in chart.planets.items():
            if a_name != p_name and check_aspect(a_data, p_data.rasi_num):
                a_house = get_house_dist(a_data.rasi_num, chart.ascendant.rasi_num)
                aspects.append(f"{pl(a_name)} ({a_house}-{T['house_label']})")
        seen_by_text = get_aspect_variation(aspects, v_seed)
        
        meaning_key = f"{kb_prefix}_{p_name.name}_{house}_MEANING"
        timing_key = f"{kb_prefix}_{p_name.name}_{house}_TIMING"
        practice_key = f"{kb_prefix}_{p_name.name}_{house}_PRACTICE"
        
        meaning_text = get_kb(meaning_key, f"The presence of {pl(p_name)} in House {house} creates a unique pattern of destiny, blending the inherent qualities of the planet with the specific life sector represented by this house.")
        timing_text = get_kb(timing_key, f"Significant developments related to this placement will unfold during the planetary periods (Dashas) of {pl(p_name)} or the lords of related houses.")
        practice_text = get_kb(practice_key, f"To optimize the energy of this placement, focus on expressing the positive archetypes of {pl(p_name)} through the activities of House {house}.")
        
        return f"""<div style='margin-bottom: 25px;'>
            <p><strong>{T['fact_label']}</strong> {fact_text}</p>
            <p><strong>{T['seen_by_label']}</strong> {seen_by_text}</p>
            <p><strong>{T['meaning_label']}</strong> {meaning_text} <span style='font-size: 0.7em; color: #999;'>[{meaning_key}]</span></p>
            <p><strong>{T['timing_label']}</strong> {timing_text} <span style='font-size: 0.7em; color: #999;'>[{timing_key}]</span></p>
            <p><strong>{T['practice_label']}</strong> {practice_text} <span style='font-size: 0.7em; color: #999;'>[{practice_key}]</span></p>
        </div>"""

    html = f"""<!DOCTYPE html>
    <html lang="{lang}"><head><meta charset="UTF-8"><style>
    @font-face {{ font-family: 'Noto Sans Tamil'; src: url(data:font/ttf;base64,{tamil_b64}) format('truetype'); }}
    body {{ font-family: 'Noto Sans Tamil', sans-serif; margin: 40px; line-height: 1.6; color: #333; font-size: 14px; }}
    h1 {{ text-align: center; border-bottom: 2px solid #000; padding-bottom: 10px; font-size: 28px; }}
    h2 {{ color: #1a1a1a; border-left: 5px solid #1a1a1a; padding-left: 10px; margin-top: 35px; font-size: 22px; }}
    h3 {{ margin-top: 25px; color: #333; border-bottom: 1px solid #ccc; padding-bottom: 5px; font-size: 18px; }}
    h4 {{ margin-top: 20px; font-size: 16px; color: #444; }}
    .section {{ margin-bottom: 40px; }}
    .page-break {{ page-break-after: always; }}
    table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; table-layout: fixed; }}
    th, td {{ border: 1px solid #000; padding: 8px; text-align: left; word-wrap: break-word; }}
    th {{ background-color: #f2f2f2; }}
    .red {{ color: #d93025; font-weight: bold; }} .green {{ color: #188038; font-weight: bold; }} .amber {{ color: #e37400; font-weight: bold; }}
    p {{ margin-bottom: 15px; text-align: justify; }}
    ul {{ margin-bottom: 15px; }}
    li {{ margin-bottom: 8px; }}
    </style></head><body>
    <div class="section"><h1>{T['report_title']}</h1>
    <p><i>{T['disclaimer']}</i></p>
    <div class='page-break'></div>
    <h2>{T['how_to_read_title']}</h2>
    <p>{T['how_to_read_desc']}</p>
    <div class='page-break'></div>
    <h2>{T['section_1_title']}</h2>
    <table style="width: auto;">
    <tr><td><strong>{T['name']}:</strong></td><td>{bd.name if bd else 'Unknown'}</td></tr>
    <tr><td><strong>{T['gender']}:</strong></td><td>{pl(bd.gender.value) if bd else 'Unknown'}</td></tr>
    <tr><td><strong>{T['dob']}:</strong></td><td>{f'{bd.year}-{bd.month:02d}-{bd.day:02d}' if bd else 'Unknown'}</td></tr>
    <tr><td><strong>{T['tob']}:</strong></td><td>{f'{bd.hour:02d}:{bd.minute:02d}' if bd else 'Unknown'}</td></tr>
    <tr><td><strong>{T['pob']}:</strong></td><td>{getattr(bd, 'place', 'Unknown') if bd else 'Unknown'}</td></tr>
    <tr><td><strong>{T['tz_offset']}:</strong></td><td>{chart.tz_str} ({chart.tz_offset_hours} hours from UTC)</td></tr>
    <tr><td><strong>{T['jd']}:</strong></td><td>{chart.julian_day_ut:.6f}</td></tr>
    <tr><td><strong>{T['ayanamsa']}:</strong></td><td>Lahiri ({format_deg(chart.ayanamsa)})</td></tr>
    </table>
    <p>{T['jd_expl']}</p>
    <h3>{T['summary_title']}</h3>
    <p>{T['chart_summary_expl']}</p>
    <ul>
    <li>{T['lagna_summary'].format(sign=sn(chart.ascendant.rasi_num))}</li>
    <li>{T['moon_summary'].format(sign=sn(chart.planets[PlanetName.MOON].rasi_num), nak=pl(chart.planets[PlanetName.MOON].nakshatra.nakshatra_name))}</li>
    <li>{T['sun_summary'].format(sign=sn(chart.planets[PlanetName.SUN].rasi_num))}</li>
    </ul>
    </div>
    <div class='page-break'></div>
    <div class="section"><h2>{T['section_2_title']}</h2>
    <p>{T['chart_desc']}</p>
    {generate_svg_chart(chart, T['rasi_chart'], False, lang)}<br/>
    {generate_svg_chart(chart, T['navamsa_chart'], True, lang)}
    <div class='page-break'></div>
    <h3>{T['house_analysis_title']}</h3>
    <p>{T['house_analysis_desc']}</p>"""
    
    for h in range(1, 13):
        occ_names = [p_name for p_name, p_data in chart.planets.items() if get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num) == h]
        if occ_names:
            html += f"<h4>{T['house_label']} {h} ({sn(get_house_sign(chart.ascendant.rasi_num, h))})</h4>"
            html += f"<p>{get_house_meaning(h, lang)}</p>"
            occ_str = ", ".join([pl(p) for p in occ_names])
            html += f"<p><strong>{T['occupied_by']}:</strong> {occ_str}</p>"
            for p in occ_names: html += build_paragraph(p, "KB_PLANET_IN_HOUSE", h)

    html += f"""</div><div class='page-break'></div><div class="section"><h2>{T['section_3_title']}</h2>
    <p>{T['prasna_desc']}</p>
    <p>{T['prasna_expl']}</p>"""
    now_dt = datetime.datetime.now(datetime.timezone.utc)
    prasna_bd = BirthData(name="Prasna", gender=bd.gender if bd else Gender.MALE, year=now_dt.year, month=now_dt.month, day=now_dt.day, hour=now_dt.hour, minute=now_dt.minute, place=bd.place if bd else "Current Location", lat=bd.lat if bd else 0, lon=bd.lon if bd else 0, tz_offset_hours=0)
    prasna_chart = generate_chart(prasna_bd); prasna_res = evaluate_prasna(prasna_chart, 1, lang)
    html += f"""<p>{T['prasna_lagna_lord'].format(lagna_lord=pl(prasna_res['lagna_lord']), karya_lord=pl(prasna_res['karya_lord']))}</p><p><strong>{T['verdict']}:</strong> {prasna_res['outcome']}</p><ul>"""
    for r in prasna_res['reasons']: html += f"<li>{r}</li>"
    html += f"</ul></div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_4_title']}</h2>
    <table><tr><th>{T['planet']}</th><th>{T['degree_label']}</th><th>{T['rasi_label']}</th><th>{T['rasi_lord_label']}</th><th>{T['house_label']}</th><th>{T['nakshatra_label']}</th><th>{T['pada_label']}</th><th>{T['nak_lord_label']}</th><th>{T['retro_label']}</th><th>{T['dignity_label']}</th></tr>"""
    for p_name, p_data in chart.planets.items():
        h_idx = get_house_dist(p_data.rasi_num, chart.ascendant.rasi_num); r_lord = RASI_LORDS[p_data.rasi]; dig = calc_dignity(p_data); retro = T['yes'] if getattr(p_data, 'is_retrograde', False) else T['no']
        html += f"<tr><td>{pl(p_name)}</td><td>{format_deg(p_data.degree_in_rasi)}</td><td>{sn(p_data.rasi_num)}</td><td>{pl(r_lord)}</td><td>{h_idx}</td><td>{pl(p_data.nakshatra.nakshatra_name)}</td><td>{p_data.nakshatra.pada}</td><td>{pl(p_data.nakshatra.lord)}</td><td>{retro}</td><td>{dig}</td></tr>"
    html += f"</table><h3>{T['deep_dive_title']}</h3>"
    for p_name in chart.planets: 
        html += f"<h4>{pl(p_name)}</h4>"
        html += build_paragraph(p_name, "KB_PLANET_DETAIL", 200)
    html += "</div><div class='page-break'></div>"

    moon_nak = chart.planets[PlanetName.MOON].nakshatra; dashas = calculate_vimshottari(moon_nak.lord, moon_nak.degree_in_nakshatra, chart.julian_day_ut); roles = get_functional_roles(chart.ascendant.rasi_num)
    def get_p_roles(p):
        r = []
        if p in roles["Yogakarakas"]: r.append("Yogakaraka")
        if p in roles["Marakas"]: r.append("Maraka")
        if p == roles["Badhakesh"]: r.append("Badhaka")
        return r
    html += f"""<div class="section"><h2>{T['section_5_title']}</h2><p>{T['dasha_desc']}</p>"""
    now = datetime.datetime.now()
    current_md_idx = 0
    for i, md in enumerate(dashas):
        try:
            sy = int(md.start_date.split("-")[0]); ey = int(md.end_date.split("-")[0])
            if sy <= now.year <= ey: current_md_idx = i; break
        except: pass
    
    for i, md in enumerate(dashas):
        html += f"<h3 style='background-color: #eee; padding: 5px;'>{T['mahadasha']}: {pl(md.lord)} ({md.start_date} to {md.end_date})</h3>"
        v_idx = (i % 4) + 1
        html += f"<p>{T[f'md_period_expl_{v_idx}'].format(md_lord=pl(md.lord))}</p>"
        
        if not hasattr(md, 'sub_periods') or not md.sub_periods: continue
             
        html += f"<table><tr><th>{T['antardasha']}</th><th>{T['dates']}</th><th>{T['vibrational_score']}</th><th>{T['reason']}</th></tr>"
        for ad in md.sub_periods:
            md_p = chart.planets[md.lord]; ad_p = chart.planets[ad.lord]; nat = NAISARGIKA_MAITRI[md.lord].get(ad.lord, "Neutral"); tat = get_tatkalika_maitri(md_p.rasi_num, ad_p.rasi_num); rel = get_panchadha_maitri(nat, tat)
            score = compute_timing_score(md.lord, ad.lord, get_p_roles(md.lord), get_p_roles(ad.lord), calc_dignity(md_p), calc_dignity(ad_p), get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num), get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num), rel); color = get_period_color(score); is_current_ad = False
            try:
                # Better date parsing
                s_parts = ad.start_date.split("-")
                e_parts = ad.end_date.split("-")
                start_dt = datetime.datetime(int(s_parts[0]), int(s_parts[1]), int(s_parts[2]))
                end_dt = datetime.datetime(int(e_parts[0]), int(e_parts[1]), int(e_parts[2]))
                if start_dt <= now <= end_dt: is_current_ad = True
            except: pass
            md_h = get_house_dist(md_p.rasi_num, chart.ascendant.rasi_num)
            ad_h = get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num)
            md_d = format_deg(md_p.degree_in_rasi)
            ad_d = format_deg(ad_p.degree_in_rasi)
            row_style = "style='background-color: #ffffcc;'" if is_current_ad else ""; 
            reason = T['dasha_reason_template'].format(md_lord=pl(md.lord), ad_lord=pl(ad.lord), md_house=md_h, ad_house=ad_h, md_deg=md_d, ad_deg=ad_d)
            html += f"<tr {row_style}><td>{pl(ad.lord)} {' ' + T['current'] if is_current_ad else ''}</td><td>{ad.start_date} to {ad.end_date}</td><td class='{color.lower()}'>{score} ({color})</td><td>{reason}</td></tr>"
            
            # Expanded AD info to increase page count
            action_text = T['ad_action'] if color == 'GREEN' else T['ad_careful_observation']
            v_ad_idx = int(ad_p.norm_degree + md_p.norm_degree)
            ad_text = get_ad_expl(pl(md.lord), pl(ad.lord), get_house_dist(ad_p.rasi_num, chart.ascendant.rasi_num), color, score, sn(ad_p.rasi_num), action_text, v_ad_idx)
            html += f"<tr><td colspan='4'><p style='font-size:0.95em;'>{ad_text}</p></td></tr>"
            
            if is_current_ad and hasattr(ad, 'sub_periods') and ad.sub_periods:
                html += f"<tr><td colspan='4' style='font-size: 0.9em; padding-left: 20px;'><strong>{T['pratyantardasha']}:</strong><ul>"
                for j, pd in enumerate(ad.sub_periods):
                    pd_v_num = (j % 4) + 1
                    pd_reason = T[f'pd_reason_template_{pd_v_num}'].format(pd_lord=pl(pd.lord))
                    html += f"<li>{pl(pd.lord)} ({pd.start_date} to {pd.end_date}): {pd_reason}</li>"
                html += "</ul></td></tr>"
        html += "</table>"
    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_6_title']}</h2><p>{T['chara_desc']}</p>"""
    ck = get_chara_karakas(chart.planets)
    for karaka, p_name in ck.items():
        if p_name: html += f"<h3>{karaka} ({pl(p_name)})</h3>" + build_paragraph(p_name, f"KB_CHARA_{karaka.upper()}", 0)
    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_7_title']}</h2><p>{T['sthira_desc']}</p>"""
    for p_name in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]:
        html += f"<h3>{pl(p_name)}</h3>" + build_paragraph(p_name, "KB_STHIRA", 0)
    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_8_title']}</h2><p>{T['functional_desc']}</p>"""
    for p_name in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN]:
        html += f"<h3>{pl(p_name)}</h3>" + build_paragraph(p_name, "KB_ROLE", 0)
    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_9_title']}</h2><p>{T['bhava_desc']}</p>"""
    for h in range(1, 13):
        karaka = {1: PlanetName.SUN, 2: PlanetName.JUPITER, 3: PlanetName.MARS, 4: PlanetName.MOON, 5: PlanetName.JUPITER, 6: PlanetName.SATURN, 7: PlanetName.VENUS, 8: PlanetName.SATURN, 9: PlanetName.JUPITER, 10: PlanetName.MERCURY, 11: PlanetName.JUPITER, 12: PlanetName.SATURN}[h]
        html += f"<h3>{T['house_label']} {h} ({pl(karaka)} Karaka)</h3>" + build_paragraph(karaka, "KB_BHAVA", h)
    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_10_title']}</h2><p>{T['karmic_desc']}</p>"""
    html += f"<h3>{pl(PlanetName.RAHU)}</h3>" + build_paragraph(PlanetName.RAHU, "KB_KARMIC", 0)
    html += f"<h3>{pl(PlanetName.KETU)}</h3>" + build_paragraph(PlanetName.KETU, "KB_KARMIC", 0)
    
    # Arudha Lagna
    if chart.arudha_lagna_rasi_num:
        html += f"<h3>{T['arudha_lagna']} ({sn(chart.arudha_lagna_rasi_num)})</h3>"
        html += f"<p>{T['arudha_desc'].format(sign=sn(chart.arudha_lagna_rasi_num))}</p>"
        
    # Gulika/Mandi
    if chart.gulika_rasi_num:
        html += f"<h3>{T['gulika']} ({sn(chart.gulika_rasi_num)})</h3>"
        html += f"<p>{T['gulika_desc'].format(sign=sn(chart.gulika_rasi_num))}</p>"

    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['section_11_title']}</h2><p>{T['life_desc']}</p>"""
    for area, house_idx, planets in [
        ("Career", 10, [PlanetName.SUN, PlanetName.SATURN]),
        ("Business", 7, [PlanetName.MERCURY, PlanetName.JUPITER]),
        ("Love", 7, [PlanetName.VENUS, PlanetName.MOON]),
        ("Family", 2, [PlanetName.MOON, PlanetName.JUPITER]),
        ("Travel", 9, [PlanetName.RAHU, PlanetName.MOON]),
        ("Spiritual", 12, [PlanetName.JUPITER, PlanetName.KETU])
    ]:
        html += f"<h3>{T[area]}</h3>"
        h_sign = get_house_sign(chart.ascendant.rasi_num, house_idx)
        h_lord = RASI_LORDS[RASI_NAMES[h_sign-1]]
        html += f"<p>Analysis for {T[area]} involves House {house_idx} ({sn(h_sign)}) and its lord {pl(h_lord)}. "
        html += f"The primary significators are {', '.join([pl(p) for p in planets])}.</p>"
        
        rid = f"KB_LIFE_{area.upper()}"
        html += f"<p>{get_kb(rid, 'Detailed forecast for this area.')} <span style='font-size: 0.7em; color: #999;'>[{rid}]</span></p>"
        
        # Add dynamic reasoning
        html += f"<p>Currently, the influence of {pl(h_lord)} and its placement in House {get_house_dist(chart.planets[h_lord].rasi_num, chart.ascendant.rasi_num)} shapes your experiences in this area.</p>"
        
    html += "</div><div class='page-break'></div>"

    html += f"""<div class="section"><h2>{T['appendix_title']}</h2><p>{T['appendix_desc']}</p>
    <h3>{T['glossary_title']}</h3>
    <ul>
        <li><strong>Lagna:</strong> The Ascendant, the sign rising on the eastern horizon at the moment of birth.</li>
        <li><strong>Rasi:</strong> The zodiac sign in which the Moon is placed.</li>
        <li><strong>Nakshatra:</strong> A lunar mansion, one of the 27 sectors of the ecliptic.</li>
        <li><strong>Dasha:</strong> A planetary period in Vedic timing systems.</li>
        <li><strong>Bhava:</strong> An astrological house.</li>
        <li><strong>Yoga:</strong> A specific planetary combination.</li>
        <li><strong>Drishti:</strong> A planetary aspect or gaze.</li>
    </ul>
    </div></body></html>"""
    return html
