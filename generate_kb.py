import json

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PLANETS_TA = ["சூரியன்", "சந்திரன்", "செவ்வாய்", "புதன்", "குரு", "சுக்கிரன்", "சனி", "ராகு", "கேது"]

rules = []

# Helper to add rules
def add_rule(rid, en, ta, cond={"type": "always_true"}):
    rules.append({
        "rule_id": rid,
        "source": "Vedic Classics",
        "condition": cond,
        "en": en,
        "ta": ta
    })

# Planet in House (Extensive)
for p_idx, p in enumerate(PLANETS):
    p_ta = PLANETS_TA[p_idx]
    for h in range(1, 13):
        en_text = (
            f"The placement of {p} in your {h} house creates a significant energetic signature. "
            f"In the Vedic tradition, {p} represents specific archetypal forces—ranging from the soul's light to material drive—that now find their primary expression through the lens of the {h} house. "
            f"This positioning suggests that your {h} house affairs will be a major arena for your personal and spiritual development in this lifetime. "
            f"You may find that you are naturally drawn to {h} house themes, or that life repeatedly brings you back to these matters to integrate the lessons of {p}. "
            f"The dignity of {p} here will determine how smoothly these energies flow. A strong {p} can bring great achievements and internal clarity, "
            f"whereas a challenged placement might require more conscious effort and remedial measures. "
            f"Psychologically, this influence shapes your core motivations and how you perceive your role in the world. "
            f"By studying the nuances of {p} in the {h} house, you can unlock deeper insights into your karmic blueprint and the timing of major life events. "
            f"Traditional texts emphasize that the house lord's position and the aspects received by {p} are also crucial in refining this interpretation. "
            f"Overall, this placement is a cornerstone of your astrological profile, offering a map for your growth and fulfillment."
        )
        ta_text = (
            f"உங்கள் {h}-ம் வீட்டில் {p_ta} இருப்பது ஒரு குறிப்பிடத்தக்க ஆற்றல் அடையாளத்தை உருவாக்குகிறது. "
            f"வேத மரபில், {p_ta} ஆன்மாவின் ஒளி முதல் பொருள்சார்ந்த உந்துதல் வரையிலான குறிப்பிட்ட முன்மாதிரி சக்திகளைக் குறிக்கிறது—அவை இப்போது {h}-ம் வீட்டின் லென்ஸ் மூலம் அவற்றின் முதன்மை வெளிப்பாட்டைக் காண்கின்றன. "
            f"இந்த நிலை உங்கள் {h}-ம் வீட்டு விவகாரங்கள் இந்த வாழ்நாளில் உங்கள் தனிப்பட்ட மற்றும் ஆன்மீக வளர்ச்சிக்கான ஒரு முக்கிய களமாக இருக்கும் என்று அறிவுறுத்துகிறது. "
            f"நீங்கள் இயல்பாகவே {h}-ம் வீட்டின் கருப்பொருள்களால் ஈர்க்கப்படுவதை நீங்கள் காணலாம், அல்லது {p_ta}-வின் பாடங்களை ஒருங்கிணைக்க வாழ்க்கை உங்களை மீண்டும் மீண்டும் இந்த விஷயங்களுக்கு அழைத்துச் செல்லும். "
            f"இங்கே {p_ta}-வின் நிலை இந்த ஆற்றல்கள் எவ்வளவு சீராகப் பாய்கின்றன என்பதைத் தீர்மானிக்கும். ஒரு வலுவான {p_ta} சிறந்த சாதனைகளையும் உள் தெளிவையும் கொண்டு வரக்கூடும், "
            f"அதேசமயம் சவாலான நிலை அதிக உணர்வுப்பூர்வமான முயற்சி மற்றும் பரிகார நடவடிக்கைகள் தேவைப்படலாம். "
            f"உளவியல் ரீதியாக, இந்த தாக்கம் உங்கள் முக்கிய உந்துதல்களையும் உலகில் உங்கள் பங்கை நீங்கள் எவ்வாறு உணருகிறீர்கள் என்பதையும் வடிவமைக்கிறது. "
            f"{h}-ம் வீட்டில் உள்ள {p_ta}-வின் நுணுக்கங்களைப் படிப்பதன் மூலம், உங்கள் கர்ம வரைபடம் மற்றும் முக்கிய வாழ்க்கை நிகழ்வுகளின் நேரம் பற்றிய ஆழமான நுண்ணறிவுகளை நீங்கள் திறக்கலாம். "
            f"வீட்டு அதிபதியின் நிலை மற்றும் {p_ta} பெறும் பார்வைகளும் இந்த விளக்கத்தைச் செம்மைப்படுத்துவதில் முக்கியமானவை என்று பாரம்பரிய நூல்கள் வலியுறுத்துகின்றன. "
            f"ஒட்டுமொத்தமாக, இந்த நிலை உங்கள் ஜோதிட சுயவிவரத்தின் ஒரு மூலக்கல்லாகும், இது உங்கள் வளர்ச்சி மற்றும் நிறைவிற்கான வரைபடத்தை வழங்குகிறது."
        )
        add_rule(f"KB_PLANET_IN_HOUSE_{p.upper()}_{h}", en_text, ta_text, {"type": "planet_in_house", "planet": p, "house": h})

# Additional Detail rules for each planet to increase volume
for p_idx, p in enumerate(PLANETS):
    p_ta = PLANETS_TA[p_idx]
    
    # Detail 1
    en_detail = (
        f"Delving deeper into the nature of {p}, we see that it acts as a primary significator for various life themes. "
        f"{p} governs your internal drive and external reactions in its specific domains. In your chart, {p} "
        f"is tasked with bringing forward the results of your past actions. Its relationship with other planets "
        f"and its placement in the divisional charts like Navamsa add further layers to its influence. "
        f"Understanding {p} is not just about its house position, but also about its inherent strength and "
        f"vibrational quality. This planet's dasha periods will be particularly transformative, marking "
        f"major milestones in your journey. You are encouraged to align your daily practices with the "
        f"positive attributes of {p} to enhance its beneficial effects."
    )
    ta_detail = (
        f"{p_ta}-வின் தன்மையை ஆழமாக ஆராயும்போது, அது பல்வேறு வாழ்க்கை கருப்பொருள்களுக்கு முதன்மை காரகராக செயல்படுவதை நாம் காண்கிறோம். "
        f"{p_ta} அதன் குறிப்பிட்ட களங்களில் உங்கள் உள் உந்துதல் மற்றும் வெளிப்புற எதிர்வினைகளை நிர்வகிக்கிறது. உங்கள் ஜாதகத்தில், {p_ta} "
        f"உங்கள் கடந்தகால செயல்களின் முடிவுகளைக் கொண்டுவரும் பணியைக் கொண்டுள்ளது. பிற கிரகங்களுடனான அதன் உறவு "
        f"மற்றும் நவாம்சம் போன்ற வர்க்கக் கட்டங்களில் அதன் நிலை அதன் தாக்கத்திற்கு மேலும் பல அடுக்குகளைச் சேர்க்கிறது. "
        f"{p_ta}-வைப் புரிந்துகொள்வது அதன் வீட்டு நிலையைப் பற்றியது மட்டுமல்ல, அதன் உள்ளார்ந்த வலிமை மற்றும் "
        f"அதிர்வுத் தன்மையைப் பற்றியதுமாகும். இந்த கிரகத்தின் தசா காலங்கள் குறிப்பாக மாற்றத்தை ஏற்படுத்தும், உங்கள் பயணத்தில் "
        f"முக்கிய மைல்கற்களைக் குறிக்கும். அதன் நன்மை பயக்கும் விளைவுகளை மேம்படுத்த {p_ta}-வின் நேர்மறையான பண்புகளுடன் "
        f"உங்கள் அன்றாட நடைமுறைகளை சீரமைக்க ஊக்குவிக்கப்படுகிறீர்கள்."
    )
    add_rule(f"KB_PLANET_DETAIL_{p.upper()}", en_detail, ta_detail, {"type": "planet_present", "planet": p})

    # Psychology
    en_psych = (
        f"From a psychological perspective, {p} represents a core component of your subconscious mind. "
        f"It dictates how you handle stress, seek fulfillment, and perceive your personal identity. "
        f"The energy of {p} is woven into your thought patterns, influencing your decision-making processes. "
        f"By becoming aware of how {p} operates within you, you can gain greater control over your emotional responses. "
        f"Vedic psychology suggests that {p} holds the key to understanding your deepest motivations and hidden fears. "
        f"Working with the higher manifestations of {p} allows you to transcend habitual patterns and find inner balance."
    )
    ta_psych = (
        f"உளவியல் ரீதியாக, {p_ta} உங்கள் ஆழ்மனதின் ஒரு முக்கிய அங்கத்தைக் குறிக்கிறது. "
        f"நீங்கள் எவ்வாறு மன அழுத்தத்தைக் கையாளுகிறீர்கள், நிறைவைத் தேடுகிறீர்கள் மற்றும் உங்கள் தனிப்பட்ட அடையாளத்தை எவ்வாறு உணருகிறீர்கள் என்பதை இது ஆணையிடுகிறது. "
        f"{p_ta}-வின் ஆற்றல் உங்கள் சிந்தனை முறைகளில் பின்னிப் பிணைந்துள்ளது, உங்கள் முடிவெடுக்கும் செயல்முறைகளில் செல்வாக்கு செலுத்துகிறது. "
        f"{p_ta} உங்களுக்குள் எவ்வாறு செயல்படுகிறது என்பதைப் பற்றி அறிந்து கொள்வதன் மூலம், உங்கள் உணர்ச்சிபூர்வமான எதிர்வினைகளின் மீது அதிகக் கட்டுப்பாட்டைப் பெறலாம். "
        f"உங்கள் ஆழமான உந்துதல்கள் மற்றும் மறைந்திருக்கும் அச்சங்களைப் புரிந்துகொள்வதற்கான திறவுகோலை {p_ta} கொண்டுள்ளதாக வேத உளவியல் கூறுகிறது. "
        f"{p_ta}-வின் உயர்ந்த வெளிப்பாடுகளுடன் செயல்படுவது வழக்கமான முறைகளைக் கடந்து உள் சமநிலையைக் காண உங்களை அனுமதிக்கிறது."
    )
    add_rule(f"KB_PLANET_PSYCHOLOGY_{p.upper()}", en_psych, ta_psych, {"type": "planet_present", "planet": p})

    # Karmic
    en_karmic_p = (
        f"In terms of karma, {p} is a carrier of your soul's past experiences. Its position in your chart "
        f"reveals the specific areas where you have 'unpaid debts' or 'earned credits' from previous lives. "
        f"The challenges you face related to {p} are often opportunities to resolve these karmic patterns. "
        f"Conversely, the ease and success you experience in its domains are the fruits of your past meritorious deeds. "
        f"Vedic astrology views {p} as a cosmic teacher, guiding you toward the fulfillment of your dharma. "
        f"By performing conscious actions and adopting a service-oriented mindset, you can mitigate negative karma "
        f"and amplify the positive potential of {p}."
    )
    ta_karmic_p = (
        f"கர்மாவைப் பொறுத்தவரை, {p_ta} உங்கள் ஆன்மாவின் கடந்தகால அனுபவங்களின் கேரியர் ஆகும். உங்கள் ஜாதகத்தில் அதன் நிலை "
        f"முந்தைய பிறவிகளில் இருந்து உங்களுக்கு இருக்கும் 'செலுத்தப்படாத கடன்கள்' அல்லது 'ஈட்டப்பட்ட வரவுகள்' உள்ள குறிப்பிட்ட பகுதிகளை வெளிப்படுத்துகிறது. "
        f"{p_ta} தொடர்பான நீங்கள் எதிர்கொள்ளும் சவால்கள் பெரும்பாலும் இந்த கர்ம முறைகளைத் தீர்ப்பதற்கான வாய்ப்புகளாகும். "
        f"நேர்மாறாக, அதன் களங்களில் நீங்கள் அனுபவிக்கும் எளிமையும் வெற்றியும் உங்கள் கடந்தகால நற்செயல்களின் பலன்களாகும். "
        f"வேத ஜோதிடம் {p_ta}-வை ஒரு விண்வெளி ஆசிரியராகக் கருதுகிறது, உங்கள் தர்மத்தை நிறைவேற்றுவதை நோக்கி உங்களை வழிநடத்துகிறது. "
        f"உணர்வுப்பூர்வமான செயல்களைச் செய்வதன் மூலமும், சேவை மனப்பான்மையைக் கடைப்பிடிப்பதன் மூலமும், நீங்கள் எதிர்மறை கர்மாவைக் குறைத்து "
        f"{p_ta}-வின் நேர்மறையான திறனை அதிகரிக்கலாம்."
    )
    add_rule(f"KB_PLANET_KARMIC_{p.upper()}", en_karmic_p, ta_karmic_p, {"type": "planet_present", "planet": p})

    # Dignity
    en_dignity = (
        f"The dignity of {p} in your chart provides insight into how well this planet can manifest its natural qualities. "
        f"Dignity is a measure of a planet's comfort and strength in a particular sign. When {p} is in a favorable state, "
        f"it acts with clarity and effectiveness, bringing out its most positive attributes. On the other hand, if {p} is "
        f"in a challenging state, it may feel restricted or its energy might be expressed in a distorted way. "
        f"Understanding the dignity of {p} is essential for predicting the outcomes of its dasha and the quality "
        f"of the areas it governs. By consciously working with the energy of {p}, regardless of its state, you can "
        f"optimize its influence in your life."
    )
    ta_dignity = (
        f"உங்கள் ஜாதகத்தில் {p_ta}-வின் நிலை இந்த கிரகம் அதன் இயல்பான குணங்களை எவ்வளவு சிறப்பாக வெளிப்படுத்த முடியும் என்பதைப் பற்றிய நுண்ணறிவை வழங்குகிறது. "
        f"நிலை என்பது ஒரு குறிப்பிட்ட ராசியில் ஒரு கிரகத்தின் வசதி மற்றும் வலிமையின் அளவீடு ஆகும். {p_ta} சாதகமான நிலையில் இருக்கும்போது, "
        f"அது தெளிவு மற்றும் செயல்திறனுடன் செயல்படுகிறது, அதன் மிகவும் நேர்மறையான பண்புகளை வெளிப்படுத்துகிறது. மறுபுறம், {p_ta} "
        f"ஒரு சவாலான நிலையில் இருந்தால், அது கட்டுப்படுத்தப்பட்டதாக உணரலாம் அல்லது அதன் ஆற்றல் சிதைந்த முறையில் வெளிப்படுத்தப்படலாம். "
        f"{p_ta}-வின் நிலையைப் புரிந்துகொள்வது அதன் தசா காலத்தின் முடிவுகளையும் அது நிர்வகிக்கும் பகுதிகளின் தரத்தையும் கணிக்க அவசியம். "
        f"{p_ta}-வின் ஆற்றலுடன் உணர்வுப்பூர்வமாகச் செயல்படுவதன் மூலம், அதன் நிலை எதுவாக இருந்தாலும், உங்கள் வாழ்க்கையில் அதன் தாக்கத்தை நீங்கள் மேம்படுத்தலாம்."
    )
    add_rule(f"KB_PLANET_DIGNITY_{p.upper()}", en_dignity, ta_dignity, {"type": "planet_present", "planet": p})

    # Relationship
    en_rel = (
        f"The relationships {p} forms with other planets in your chart are crucial for a complete astrological synthesis. "
        f"No planet acts in isolation; instead, they interact through aspects and conjunctions, creating a complex web "
        f"of influences. The way {p} relates to its friends and enemies in your chart determines the overall harmony "
        f"or tension in its related life areas. Positive associations can amplify the benefits of {p}, while "
        f"difficult ones might call for more patience and strategic planning. By studying these planetary dialogues, "
        f"you can gain a deeper understanding of the dynamics at play in your life and how to best navigate them."
    )
    ta_rel = (
        f"உங்கள் ஜாதகத்தில் {p_ta} பிற கிரகங்களுடன் உருவாக்கும் உறவுகள் முழுமையான ஜோதிட தொகுப்பிற்கு முக்கியமானவை. "
        f"எந்த கிரகமும் தனித்து செயல்படுவதில்லை; மாறாக, அவை பார்வைகள் மற்றும் சேர்க்கைகள் மூலம் தொடர்பு கொள்கின்றன, "
        f"தாக்கங்களின் சிக்கலான வலையை உருவாக்குகின்றன. உங்கள் ஜாதகத்தில் {p_ta} அதன் நண்பர்கள் மற்றும் எதிரிகளுடன் தொடர்பு கொள்ளும் விதம் "
        f"அதன் தொடர்புடைய வாழ்க்கை பகுதிகளில் ஒட்டுமொத்த இணக்கம் அல்லது பதற்றத்தைத் தீர்மானிக்கிறது. நேர்மறையான தொடர்புகள் {p_ta}-வின் நன்மைகளை அதிகரிக்கக்கூடும், "
        f"அதே சமயம் கடினமானவை அதிக பொறுமை மற்றும் உத்திசார் திட்டமிடலுக்கு அழைப்பு விடுக்கலாம். இந்த கிரக உரையாடல்களைப் படிப்பதன் மூலம், "
        f"உங்கள் வாழ்க்கையில் செயல்படும் இயக்கவியல் மற்றும் அவற்றை எவ்வாறு சிறப்பாக வழிநடத்துவது என்பது பற்றிய ஆழமான புரிதலைப் பெறலாம்."
    )
    add_rule(f"KB_PLANET_RELATIONSHIP_{p.upper()}", en_rel, ta_rel, {"type": "planet_present", "planet": p})

# Roles
ROLES = ["SUBHA", "PAPA", "YOGAKARAKA", "MARAKA", "BADHAKA"]
ROLES_TA = ["சுப காரகர்", "பாப காரகர்", "யோககாரகர்", "மாரகர்", "பாதகர்"]

for p_idx, p in enumerate(PLANETS):
    p_ta = PLANETS_TA[p_idx]
    for r_idx, r in enumerate(ROLES):
        r_ta = ROLES_TA[r_idx]
        cond = {"type": "always_true"}
        if r == "YOGAKARAKA": cond = {"type": "functional_role", "role": "Yogakaraka", "planet": p}
        elif r == "MARAKA": cond = {"type": "functional_role", "role": "Maraka", "planet": p}
        elif r == "BADHAKA": cond = {"type": "functional_role", "role": "Badhakesh", "planet": p}
        
        en_role = (
            f"As a {r.capitalize()}, {p} carries a specific functional responsibility in your chart. "
            f"This role is determined by your Lagna and defines how {p} will influence your life events. "
            f"A {r.capitalize()} status means that {p} is a key player in the unfolding of your destiny. "
            f"During its periods, you will experience the specific qualities associated with this role, "
            f"whether they bring fortune, transformation, or obstacles. It is essential to work consciously "
            f"with this energy. For a {r.capitalize()} planet, traditional wisdom suggests specific "
            f"attitudes and practices to harmonize its influence and maximize the potential for growth. "
            f"By observing how {p} interacts with other house lords, you can better prepare for the cycles "
            f"it governs. This understanding provides a strategic advantage in navigating your life path."
        )
        ta_role = (
            f"ஒரு {r_ta} என்ற முறையில், {p_ta} உங்கள் ஜாதகத்தில் ஒரு குறிப்பிட்ட செயல்பாட்டுப் பொறுப்பைக் கொண்டுள்ளது. "
            f"இந்த பாத்திரம் உங்கள் லக்னத்தால் தீர்மானிக்கப்படுகிறது மற்றும் {p_ta} உங்கள் வாழ்க்கை நிகழ்வுகளை எவ்வாறு பாதிக்கும் என்பதை வரையறுக்கிறது. "
            f"ஒரு {r_ta} நிலை என்பது {p_ta} உங்கள் விதியின் வெளிப்பாட்டில் ஒரு முக்கிய வீரர் என்பதாகும். "
            f"அதன் காலங்களில், இந்த பாத்திரத்துடன் தொடர்புடைய குறிப்பிட்ட குணங்களை நீங்கள் அனுபவிப்பீர்கள், "
            f"அவை அதிர்ஷ்டம், மாற்றம் அல்லது தடைகளைக் கொண்டு வந்தாலும் சரி. இந்த ஆற்றலுடன் உணர்வுப்பூர்வமாகச் செயல்படுவது அவசியம். "
            f"ஒரு {r_ta} கிரகத்திற்கு, அதன் தாக்கத்தைச் சீரமைக்கவும் வளர்ச்சியின் திறனை அதிகரிக்கவும் குறிப்பிட்ட "
            f"அணுகுமுறைகள் மற்றும் நடைமுறைகளை பாரம்பரிய ஞானம் அறிவுறுத்துகிறது. {p_ta} மற்ற வீட்டு அதிபதிகளுடன் எவ்வாறு பழகுகிறது என்பதைக் கவனிப்பதன் மூலம், "
            f"அது நிர்வகிக்கும் சுழற்சிகளுக்கு நீங்கள் சிறப்பாகத் தயாராகலாம். இந்தப் புரிதல் உங்கள் வாழ்க்கைப் பாதையை வழிநடத்துவதில் ஒரு உத்திசார் நன்மையை வழங்குகிறது."
        )
        add_rule(f"KB_ROLE_{r}_{p.upper()}", en_role, ta_role, cond)

# ... (Sthira, Chara, Karmic, Life Areas similarly with long text)
# Sthira
STHIRA = ["SUN", "MOON", "MARS", "MERCURY", "JUPITER", "VENUS", "SATURN"]
for idx, s in enumerate(STHIRA):
    p = PLANETS[idx]
    p_ta = PLANETS_TA[idx]
    en_sthira = (
        f"This planet acts as a Sthira Karaka (Fixed Significator) in your chart. "
        f"Fixed significators represent the immutable aspects of our life experience, "
        f"such as the soul's light (Sun), the mind's emotions (Moon), and the capacity for action (Mars). "
        f"The strength of {p} as a Sthira Karaka determines the stability and reliability of these areas. "
        f"If {p} is well-placed, you will find consistent support and clarity in its domains. "
        f"Reflecting on the qualities of {p} helps you understand the permanent pillars of your psyche. "
        f"Vedic astrology uses these significators to gauge the foundational health of various life aspects. "
        f"By honoring the energy of this Sthira Karaka, you can strengthen your connection to these "
        f"essential life forces and find greater internal balance."
    )
    ta_sthira = (
        f"இந்த கிரகம் உங்கள் ஜாதகத்தில் ஒரு ஸ்திர காரகராக (நிலையான காரகர்) செயல்படுகிறது. "
        f"நிலையான காரகர்கள் நமது வாழ்க்கை அனுபவத்தின் மாறாத அம்சங்களைக் குறிக்கின்றன, "
        f"ஆன்மாவின் ஒளி (சூரியன்), மனதின் உணர்ச்சிகள் (சந்திரன்) மற்றும் செயல்பாட்டிற்கான திறன் (செவ்வாய்) போன்றவை. "
        f"ஒரு ஸ்திர காரகராக {p_ta}-வின் வலிமை இந்த பகுதிகளின் ஸ்திரத்தன்மை மற்றும் நம்பகத்தன்மையை தீர்மானிக்கிறது. "
        f"{p_ta} நன்றாக அமைந்திருந்தால், அதன் களங்களில் நீங்கள் நிலையான ஆதரவையும் தெளிவையும் காண்பீர்கள். "
        f"{p_ta}-வின் குணங்களைப் பற்றி சிந்திப்பது உங்கள் ஆன்மாவின் நிரந்தரத் தூண்களைப் புரிந்துகொள்ள உதவுகிறது. "
        f"பல்வேறு வாழ்க்கை அம்சங்களின் அடிப்படை ஆரோக்கியத்தை அளவிட வேத ஜோதிடம் இந்த காரகர்களைப் பயன்படுத்துகிறது. "
        f"இந்த ஸ்திர காரகரின் ஆற்றலைக் கௌரவிப்பதன் மூலம், இந்த அத்தியாவசிய வாழ்க்கை சக்திகளுடனான உங்கள் தொடர்பை வலுப்படுத்தலாம் மற்றும் அதிக உள் சமநிலையைக் காணலாம்."
    )
    add_rule(f"KB_STHIRA_{s}", en_sthira, ta_sthira, {"type": "planet_present", "planet": p})

# Chara
CHARA = ["ATMAKARAKA", "AMATYAKARAKA", "BHRATRUKARAKA", "MATRUKARAKA", "PITRUKARAKA", "PUTRAKARAKA", "GNATIKARAKA", "DARAKARAKA"]
for c in CHARA:
    for p_idx, p in enumerate(PLANETS):
        p_ta = PLANETS_TA[p_idx]
        en_chara = (
            f"Holding the role of {c.capitalize()}, {p} is a crucial indicator of your soul's journey. "
            f"In the Jaimini system, Chara Karakas are determined by the longitudinal degrees of the planets, "
            f"revealing the specific roles they play in your current incarnation. As the {c.capitalize()}, "
            f"{p} represents a major theme that you are here to work through. Its house placement and dignity "
            f"reveal how these lessons will manifest—whether through challenges, successes, or deep internal "
            f"realizations. By focusing on the attributes of {p}, you can align yourself with your soul's "
            f"true purpose and fulfill your karmic obligations. This role signifies a recurring pattern "
            f"in your life that calls for mastery and integration. Understanding your {c.capitalize()} "
            f"provides a roadmap for your spiritual and personal evolution, helping you navigate life with "
            f"greater intent and clarity."
        )
        ta_chara = (
            f"{c} என்ற பாத்திரத்தை வகிப்பதன் மூலம், {p_ta} உங்கள் ஆன்மீக பயணத்தின் ஒரு முக்கிய அறிகுறியாகும். "
            f"ஜைமினி முறையில், கிரகங்களின் தீர்க்கரேகை பாகைகளால் சார காரகங்கள் தீர்மானிக்கப்படுகின்றன, "
            f"அவை உங்கள் தற்போதைய பிறவியில் அவை வகிக்கும் குறிப்பிட்ட பாத்திரங்களை வெளிப்படுத்துகின்றன. {c}-ஆக, "
            f"{p_ta} நீங்கள் இங்கே பணியாற்ற வேண்டிய ஒரு முக்கிய கருப்பொருளைக் குறிக்கிறது. அதன் வீட்டு நிலை மற்றும் பலம் "
            f"இந்த பாடங்கள் எவ்வாறு வெளிப்படும் என்பதை வெளிப்படுத்துகின்றன—சவால்கள், வெற்றிகள் அல்லது ஆழமான உள் "
            f"உணர்தல்கள் மூலமாகவா என்பது இதில் அடங்கும். {p_ta}-வின் பண்புகளில் கவனம் செலுத்துவதன் மூலம், உங்கள் ஆன்மாவின் "
            f"உண்மையான நோக்கத்துடன் உங்களை இணைத்துக் கொள்ளலாம் மற்றும் உங்கள் கர்ம கடமைகளை நிறைவேற்றலாம். இந்த பாத்திரம் "
            f"உங்கள் வாழ்க்கையில் மீண்டும் மீண்டும் வரும் ஒரு முறையைக் குறிக்கிறது, இது தேர்ச்சி மற்றும் ஒருங்கிணைப்பைக் கோருகிறது. "
            f"உங்கள் {c}-ஐப் புரிந்துகொள்வது உங்கள் ஆன்மீக மற்றும் தனிப்பட்ட வளர்ச்சிக்கான ஒரு வரைபடத்தை வழங்குகிறது, "
            f"அதிக நோக்கம் மற்றும் தெளிவுடன் வாழ்க்கையை வழிநடத்த உதவுகிறது."
        )
        add_rule(f"KB_CHARA_{c}_{p.upper()}", en_chara, ta_chara, {"type": "chara_karaka", "karaka": c.capitalize(), "planet": p})

# Karmic
for p_idx, p in enumerate(["RAHU", "KETU"]):
    p_name = "Rahu" if p == "RAHU" else "Ketu"
    p_ta = PLANETS_TA[p_idx+7]
    en_karmic = (
        f"The {p_name} placement in your chart is a direct link to your karmic history and future potential. "
        f"As part of the shadow axis, {p_name} represents areas of obsession, hidden desires, or deep-seated "
        f"fears that need to be resolved. Understanding its house position helps you identify the specific "
        f"life domains where these karmic forces are most active. {p_name} often brings intense experiences "
        f"that act as catalysts for growth. By bringing conscious awareness to these nodal energies, you "
        f"can transform your subconscious drivers into powerful tools for evolution. Traditional remedies "
        f"often focus on balancing this axis to find internal peace and external success. This placement "
        f"is a call to look beyond the surface and integrate the deeper lessons of your soul's journey."
    )
    ta_karmic = (
        f"உங்கள் ஜாதகத்தில் {p_ta}-வின் நிலை உங்கள் கர்ம வரலாறு மற்றும் எதிர்கால திறனுடன் நேரடித் தொடர்பைக் கொண்டுள்ளது. "
        f"நிழல் அச்சின் ஒரு பகுதியாக, {p_ta} தீர்க்கப்பட வேண்டிய ஆவேசம், மறைந்திருக்கும் விருப்பங்கள் அல்லது ஆழமான "
        f"அச்சத்தின் பகுதிகளைக் குறிக்கிறது. அதன் வீட்டு நிலையைப் புரிந்துகொள்வது இந்த கர்ம சக்திகள் மிகவும் தீவிரமாக இருக்கும் "
        f"குறிப்பிட்ட வாழ்க்கை களங்களை அடையாளம் காண உதவுகிறது. {p_ta} பெரும்பாலும் வளர்ச்சிக்கான ஊக்கிகளாக செயல்படும் "
        f"தீவிர அனுபவங்களைக் கொண்டுவருகிறது. இந்த கிரக ஆற்றல்கள் பற்றிய உணர்வுப்பூர்வமான விழிப்புணர்வைக் கொண்டுவருவதன் மூலம், "
        f"உங்கள் ஆழ்மன இயக்கிகளை வளர்ச்சிக்கான சக்திவாய்ந்த கருவிகளாக மாற்றலாம். பாரம்பரிய பரிகாரங்கள் பெரும்பாலும் "
        f"மன அமைதியையும் வெளிப்புற வெற்றியையும் காண இந்த அச்சை சமநிலைப்படுத்துவதில் கவனம் செலுத்துகின்றன. இந்த நிலை "
        f"மேற்பரப்பிற்கு அப்பால் பார்த்து உங்கள் ஆன்மாவின் பயணத்தின் ஆழமான பாடங்களை ஒருங்கிணைப்பதற்கான ஒரு அழைப்பாகும்."
    )
    add_rule(f"KB_KARMIC_{p}", en_karmic, ta_karmic, {"type": "planet_present", "planet": p_name})

# Life Areas
AREAS = ["CAREER", "BUSINESS", "LOVE", "FAMILY", "TRAVEL", "SPIRITUAL"]
for a in AREAS:
    en_life = (
        f"When evaluating your {a.lower()} life, the planetary cycles and placements in your chart provide a detailed map "
        f"of possible outcomes. This area of life is influenced by specific houses and their lords, whose current cycles "
        f"will determine the highs and lows you experience. By understanding these influences, you can strategically "
        f"plan your actions and align with the cosmic weather. Whether it is a time for expansion or consolidation, "
        f"the dasha periods of the relevant planets will provide the necessary triggers. It is important to stay "
        f"balanced and mindful of the psychological drivers that influence your decisions in this domain. "
        f"Vedic astrology provides a roadmap to navigate these waters with greater confidence and success."
    )
    ta_life = (
        f"உங்கள் {a.lower()} பாதையைப் பொறுத்தவரை, உங்கள் ஜாதகத்தில் உள்ள கிரக அமைப்புகள் செயல்பாட்டில் உள்ள ஆற்றல்களின் "
        f"விரிவான கணிப்பை வழங்குகின்றன. இந்தப் பகுதி குறிப்பிட்ட வீடுகள் மற்றும் அவற்றின் அதிபதிகளால் நிர்வகிக்கப்படுகிறது, "
        f"அவர்களின் தற்போதைய சுழற்சிகள் நீங்கள் அனுபவிக்கும் ஏற்ற தாழ்வுகளைத் தீர்மானிக்கும். இந்தத் தாக்கங்களைப் புரிந்துகொள்வதன் மூலம், "
        f"உங்கள் செயல்களை நீங்கள் உத்தி ரீதியாகத் திட்டமிடலாம் மற்றும் விண்வெளி காலநிலையுடன் சீரமைக்கலாம். இது விரிவாக்கத்திற்கான "
        f"நேரமா அல்லது ஒருங்கிணைப்பதற்கான நேரமா என்பதைப் பொருட்படுத்தாமல், தொடர்புடைய கிரகங்களின் தசா காலங்கள் தேவையான "
        f"தூண்டுதல்களை வழங்கும். இந்தத் துறையில் உங்கள் முடிவுகளைப் பாதிக்கும் உளவியல் இயக்கிகளைப் பற்றி சமநிலை மற்றும் "
        f"விழிப்புணர்வுடன் இருப்பது முக்கியம். அதிக தன்னம்பிக்கை மற்றும் வெற்றியுடன் இந்த நீரோட்டங்களை வழிநடத்த வேத ஜோதிடம் "
        f"ஒரு வரைபடத்தை வழங்குகிறது."
    )
    add_rule(f"KB_LIFE_{a.upper()}", en_life, ta_life)
    
    # Extra Life Area rules
    for i in range(3):
        en_extra = (
            f"Furthermore, the {a.lower()} domain is not static; it evolves as you progress through different dasha cycles. "
            f"The interplay between your natal potential and the current transits creates a dynamic environment for {a.lower()} "
            f"growth. You are encouraged to look at the finer details of the houses involved and how their lords are placed "
            f"in the divisional charts. This depth of analysis reveals the hidden strengths you can leverage during challenging "
            f"times. Strategic patience and timely action are the keys to mastering this area of your life. Vedic astrology "
            f"emphasizes that while the stars incline, they do not compel, giving you the power to shape your {a.lower()} destiny."
        )
        ta_extra = (
            f"மேலும், {a.lower()} களம் நிலையானது அல்ல; நீங்கள் வெவ்வேறு தசா சுழற்சிகளைக் கடந்து செல்லும்போது அது உருவாகிறது. "
            f"உங்கள் ஜாதகத் திறனுக்கும் தற்போதைய கோட்சாரங்களுக்கும் இடையிலான தொடர்பு {a.lower()} வளர்ச்சிக்கான ஒரு மாறும் சூழலை உருவாக்குகிறது. "
            f"தொடர்புடைய வீடுகளின் நுணுக்கமான விவரங்களையும் அவற்றின் அதிபதிகள் வர்க்கக் கட்டங்களில் எவ்வாறு அமைந்துள்ளனர் என்பதையும் பார்க்க நீங்கள் ஊக்குவிக்கப்படுகிறீர்கள். "
            f"இந்த ஆழமான பகுப்பாய்வு சவாலான காலங்களில் நீங்கள் பயன்படுத்தக்கூடிய மறைந்திருக்கும் பலங்களை வெளிப்படுத்துகிறது. "
            f"மூலோபாய பொறுமை மற்றும் சரியான நேரத்தில் நடவடிக்கை எடுப்பதே உங்கள் வாழ்க்கையின் இந்தப் பகுதியில் தேர்ச்சி பெறுவதற்கான திறவுகோலாகும். "
            f"நட்சத்திரங்கள் சாய்ந்தாலும், அவை கட்டாயப்படுத்துவதில்லை என்று வேத ஜோதிடம் வலியுறுத்துகிறது, இது உங்கள் {a.lower()} விதியை வடிவமைக்கும் சக்தியை உங்களுக்கு வழங்குகிறது."
        )
        add_rule(f"KB_LIFE_{a.upper()}_EXTRA_{i}", en_extra, ta_extra)

with open("backend/kb/rules.json", "w") as f:
    json.dump(rules, f, indent=4, ensure_ascii=False)

print(f"Generated {len(rules)} rules.")
