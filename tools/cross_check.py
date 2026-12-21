import random
import math
import swisseph as swe
from datetime import datetime, timedelta
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart
from backend.engine.dasha import calculate_vimshottari
from backend.engine.astrology import get_chara_karakas
from backend.engine.roles import get_functional_roles

def check_random_chart():
    # Random date between 1900 and 2050
    start = datetime(1900, 1, 1)
    end = datetime(2050, 1, 1)
    random_dt = start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))
    
    lat = random.uniform(-60, 60)
    lon = random.uniform(-180, 180)
    
    bd = BirthData(
        name="Random",
        year=random_dt.year,
        month=random_dt.month,
        day=random_dt.day,
        hour=random_dt.hour,
        minute=random_dt.minute,
        lat=lat,
        lon=lon,
        tz_str="UTC"
    )
    
    chart = generate_chart(bd)
    discrepancies = []

    # 1. Nakshatra/pada boundaries
    for p_name, pos in chart.planets.items():
        expected_nak_num = int(pos.norm_degree / (13 + 1/3))
        expected_pada = int((pos.norm_degree % (13 + 1/3)) / (3 + 1/3)) + 1
        
        # We need to map the output to check if it's correct
        if pos.nakshatra.nakshatra_num != expected_nak_num + 1:
            discrepancies.append(f"Nakshatra mismatch for {p_name}: degree {pos.norm_degree}, expected nak {expected_nak_num + 1}, got {pos.nakshatra.nakshatra_num}")
        if pos.nakshatra.pada != expected_pada:
            discrepancies.append(f"Pada mismatch for {p_name}: degree {pos.norm_degree}, expected pada {expected_pada}, got {pos.nakshatra.pada}")
            
        # Navamsa mapping
        navamsa_idx = int(pos.norm_degree / (3 + 1/3))
        expected_nav_rasi = (navamsa_idx) % 12
        expected_nav_rasi_name = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ][expected_nav_rasi]
        
        if pos.navamsa_rasi.value != expected_nav_rasi_name:
            discrepancies.append(f"Navamsa mismatch for {p_name}: degree {pos.norm_degree} in {pos.rasi.value} pada {pos.nakshatra.pada}. Expected {expected_nav_rasi_name}, got {pos.navamsa_rasi.value}")

    # Check Lagna boundaries similar to planets
    lagna_degree = chart.ascendant.norm_degree
    expected_nak_num = int(lagna_degree / (13 + 1/3))
    expected_pada = int((lagna_degree % (13 + 1/3)) / (3 + 1/3)) + 1
    if chart.ascendant.nakshatra.nakshatra_num != expected_nak_num + 1:
        discrepancies.append(f"Nakshatra mismatch for Lagna: degree {lagna_degree}, expected nak {expected_nak_num + 1}, got {chart.ascendant.nakshatra.nakshatra_num}")
    if chart.ascendant.nakshatra.pada != expected_pada:
        discrepancies.append(f"Pada mismatch for Lagna: degree {lagna_degree}, expected pada {expected_pada}, got {chart.ascendant.nakshatra.pada}")

    # Functional roles
    roles = get_functional_roles(chart.ascendant.rasi_num)
    # Check if Badhaka is correct
    # 11th for movable, 9th for fixed, 7th for dual lagnas
    # Movable: Aries, Cancer, Libra, Capricorn
    # Fixed: Taurus, Leo, Scorpio, Aquarius
    # Dual: Gemini, Virgo, Sagittarius, Pisces
    lagna_rasi = chart.ascendant.rasi.value
    if lagna_rasi in ["Aries", "Cancer", "Libra", "Capricorn"]:
        badhaka_house = 11
    elif lagna_rasi in ["Taurus", "Leo", "Scorpio", "Aquarius"]:
        badhaka_house = 9
    else:
        badhaka_house = 7
    
    # Find the lord of the badhaka house
    # We need to know the rasi of the badhaka house
    rasi_names = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    lagna_idx = rasi_names.index(lagna_rasi)
    badhaka_rasi_idx = (lagna_idx + badhaka_house - 1) % 12
    badhaka_rasi = rasi_names[badhaka_rasi_idx]
    
    lords = {
        "Aries": PlanetName.MARS, "Taurus": PlanetName.VENUS, "Gemini": PlanetName.MERCURY,
        "Cancer": PlanetName.MOON, "Leo": PlanetName.SUN, "Virgo": PlanetName.MERCURY,
        "Libra": PlanetName.VENUS, "Scorpio": PlanetName.MARS, "Sagittarius": PlanetName.JUPITER,
        "Capricorn": PlanetName.SATURN, "Aquarius": PlanetName.SATURN, "Pisces": PlanetName.JUPITER
    }
    expected_badhakesh = lords[badhaka_rasi]
    
    if expected_badhakesh != roles["Badhakesh"]:
        discrepancies.append(f"Badhaka mismatch for Lagna {lagna_rasi}: expected {expected_badhakesh.value}, got {roles['Badhakesh'].value}")

    # Vimshottari balance
    # Moon's nakshatra and degree
    moon_pos = chart.planets[PlanetName.MOON]
    moon_nak_num = moon_pos.nakshatra.nakshatra_num
    moon_deg_in_nak = moon_pos.norm_degree % (13 + 1/3)
    fraction_left = 1.0 - (moon_deg_in_nak / (13 + 1/3))
    
    # Dasha lords order
    dasha_lords = [
        PlanetName.KETU, PlanetName.VENUS, PlanetName.SUN, PlanetName.MOON,
        PlanetName.MARS, PlanetName.RAHU, PlanetName.JUPITER, PlanetName.SATURN, PlanetName.MERCURY
    ]
    dasha_years = {
        PlanetName.KETU: 7, PlanetName.VENUS: 20, PlanetName.SUN: 6, PlanetName.MOON: 10,
        PlanetName.MARS: 7, PlanetName.RAHU: 18, PlanetName.JUPITER: 16, PlanetName.SATURN: 19, PlanetName.MERCURY: 17
    }
    
    first_lord_idx = (moon_nak_num - 1) % 9
    first_lord = dasha_lords[first_lord_idx]
    expected_balance_years = dasha_years[first_lord] * fraction_left
    
    dasha = calculate_vimshottari(moon_pos.nakshatra.lord, moon_deg_in_nak, chart.julian_day_ut)
    actual_balance_years = (dasha[0].end_jd - dasha[0].start_jd) / 365.2425
    
    if abs(actual_balance_years - expected_balance_years) > 0.01:
        discrepancies.append(f"Vimshottari balance mismatch: expected {expected_balance_years} years, got {actual_balance_years} years")

    # Check total length
    total_dasha_years = 0
    for d in dasha:
        total_dasha_years += (d.end_jd - d.start_jd) / 365.2425
    if abs(total_dasha_years - 120.0) > 0.001:
        discrepancies.append(f"Vimshottari total length mismatch: expected 120 years, got {total_dasha_years} years")

    # Chara Karakas
    ck = get_chara_karakas(chart.planets)
    # Check if they are sorted by degree in sign
    degrees_in_sign = []
    for role, p_name in ck.items():
        if p_name:
            deg = chart.planets[p_name].norm_degree % 30
            degrees_in_sign.append(deg)
    
    is_sorted = all(degrees_in_sign[i] >= degrees_in_sign[i+1] for i in range(len(degrees_in_sign)-1))
    if not is_sorted:
        discrepancies.append(f"Chara Karakas not sorted by degree in sign: {ck} with degrees {degrees_in_sign}")

    from backend.engine.astrology import check_aspect
    # Aspects (Graha Drishti)
    # Check that all planets aspect the 7th house from themselves
    for p1_name, p1_pos in chart.planets.items():
        # Every planet aspects 7th
        if p1_name in [PlanetName.RAHU, PlanetName.KETU]:
            # Some schools say Rahu/Ketu don't aspect, but our engine might say 5,9 or 7.
            pass
        else:
            seventh_rasi = (p1_pos.rasi_num + 7 - 1) % 12
            if seventh_rasi == 0: seventh_rasi = 12
            
            # Use engine's check_aspect
            if not check_aspect(p1_pos, seventh_rasi):
                discrepancies.append(f"Aspect missing: {p1_name} should aspect 7th house ({seventh_rasi})")
                
        # Mars 4, 8
        if p1_name == PlanetName.MARS:
            for d in [4, 8]:
                target = (p1_pos.rasi_num + d - 1) % 12
                if target == 0: target = 12
                if not check_aspect(p1_pos, target):
                    discrepancies.append(f"Aspect missing: Mars should aspect {d}th house ({target})")
                    
        # Jupiter 5, 9
        if p1_name == PlanetName.JUPITER:
            for d in [5, 9]:
                target = (p1_pos.rasi_num + d - 1) % 12
                if target == 0: target = 12
                if not check_aspect(p1_pos, target):
                    discrepancies.append(f"Aspect missing: Jupiter should aspect {d}th house ({target})")
                    
        # Saturn 3, 10
        if p1_name == PlanetName.SATURN:
            for d in [3, 10]:
                target = (p1_pos.rasi_num + d - 1) % 12
                if target == 0: target = 12
                if not check_aspect(p1_pos, target):
                    discrepancies.append(f"Aspect missing: Saturn should aspect {d}th house ({target})")
    # Check if they are sorted by degree in sign
    degrees_in_sign = []
    for role, p_name in ck.items():
        if p_name:
            deg = chart.planets[p_name].norm_degree % 30
            degrees_in_sign.append(deg)
    
    is_sorted = all(degrees_in_sign[i] >= degrees_in_sign[i+1] for i in range(len(degrees_in_sign)-1))
    if not is_sorted:
        discrepancies.append(f"Chara Karakas not sorted by degree in sign: {ck} with degrees {degrees_in_sign}")

    return discrepancies, bd

if __name__ == "__main__":
    all_discrepancies = []
    for i in range(100):
        disc, bd = check_random_chart()
        if disc:
            all_discrepancies.append({
                "input": f"{bd.year}-{bd.month}-{bd.day} {bd.hour}:{bd.minute} Lat: {bd.lat}, Lon: {bd.lon}",
                "discrepancies": disc
            })
    
    if all_discrepancies:
        print("Discrepancies found:")
        for d in all_discrepancies:
            print(f"Chart: {d['input']}")
            for disc in d['discrepancies']:
                print(f"  - {disc}")
    else:
        print("No discrepancies found in 100 random charts.")

