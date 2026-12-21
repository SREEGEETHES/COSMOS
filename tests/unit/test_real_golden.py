import json
import pytest
import datetime
from backend.engine.models import BirthData, PlanetName, RasiName
from backend.engine.core import generate_chart
from backend.engine.astrology import get_chara_karakas, get_panchang
from backend.engine.dasha import calculate_vimshottari


def parse_time(time_str):
    parts = time_str.split(':')
    return int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) > 2 else 0

def create_birth_data(input_dict):
    year, month, day = map(int, input_dict["date"].split('-'))
    hour, minute, second = parse_time(input_dict["time"])
    
    # Map +05:30 to Asia/Kolkata for testing purposes if it's not a standard IANA tz name
    tz_input = input_dict.get("tz")
    if tz_input == "+05:30":
        tz_input = "Asia/Kolkata"
        
    return BirthData(
        name=input_dict.get("name", "Anonymous"),
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        second=second,
        lat=input_dict["lat"],
        lon=input_dict["lon"],
        tz_str=tz_input
    )

def test_real_golden_chart():
    with open("tests/fixtures/golden/real_jhora_sreegeethesh.json", "r") as f:
        golden = json.load(f)
        
    birth = create_birth_data(golden["input"])
    chart = generate_chart(birth)
    
    # Check D1
    tolerance = golden["tolerance_arcmin"] / 60.0
    
    nak_name_map = {
        "Ashwini": "Aswini",
        "Ashlesha": "Aslesha",
        "Mrigashira": "Mrigasira",
        "Purva Phalguni": "Purva Phalguni",
        "Uttara Ashadha": "Uttara Ashadha",
        "Uttara Bhadrapada": "Uttara Bhadrapada",
        "Shatabhisha": "Satabhisha",
        "Dhanishta": "Dhanistha",
        "Krittika": "Kritika"
    }
    
    for planet_name_str, pos_data in golden["d1"].items():
        if planet_name_str == "Lagna":
            p_name = PlanetName.ASCENDANT
            chart_pos = chart.ascendant
        else:
            p_name = PlanetName(planet_name_str)
            chart_pos = chart.planets[p_name]
            
        assert chart_pos.rasi.value == pos_data["sign"], f"{planet_name_str} Rasi mismatch"
        
        expected_deg_in_rasi = pos_data["deg"] + pos_data["min"] / 60.0
        assert abs(chart_pos.degree_in_rasi - expected_deg_in_rasi) <= tolerance, f"{planet_name_str} Degree mismatch"
        
        chart_nak_name = chart_pos.nakshatra.nakshatra_name
        mapped_nak_name = nak_name_map.get(chart_nak_name, chart_nak_name)
        assert mapped_nak_name == pos_data["nakshatra"], f"{planet_name_str} Nakshatra mismatch"
        assert chart_pos.nakshatra.pada == pos_data["pada"], f"{planet_name_str} Pada mismatch"
        
    # Check D9
    for planet_name_str, expected_navamsa_sign in golden["d9_navamsa_signs"].items():
        if planet_name_str == "Lagna":
            chart_pos = chart.ascendant
        else:
            chart_pos = chart.planets[PlanetName(planet_name_str)]
        assert chart_pos.navamsa_rasi.value == expected_navamsa_sign, f"{planet_name_str} Navamsa mismatch"

    # Check Chara Karakas
    ck_8 = get_chara_karakas(chart.planets, scheme=8)
    expected_ck_8 = golden["chara_karakas_8_scheme"]
    
    # map short names to long names
    mapping_8 = {
        "Atma": "Atmakaraka", "Amatya": "Amatyakaraka", "Bhratri": "Bhratrukaraka",
        "Matri": "Matrukaraka", "Pitri": "Pitrukaraka", "Putra": "Putrakaraka",
        "Jnaati": "Gnatikaraka", "Dara": "Darakaraka"
    }
    for short_role, expected_planet in expected_ck_8.items():
        assert ck_8.get(mapping_8[short_role]) == PlanetName(expected_planet), f"Chara Karaka (8) {short_role} mismatch"

    ck_7 = get_chara_karakas(chart.planets, scheme=7)
    expected_ck_7 = golden["chara_karakas_7_scheme_derived"]
    
    mapping_7 = {
        "Atma": "Atmakaraka", "Amatya": "Amatyakaraka", "Bhratri": "Bhratrukaraka",
        "Matri": "Matrukaraka", "Putra": "Putrakaraka", "Gnati": "Gnatikaraka", "Dara": "Darakaraka"
    }
    for short_role, expected_planet in expected_ck_7.items():
        assert ck_7.get(mapping_7[short_role]) == PlanetName(expected_planet), f"Chara Karaka (7) {short_role} mismatch"

    # Moon star lord
    assert chart.planets[PlanetName.MOON].nakshatra.lord.value == golden["moon_star_lord"], "Moon star lord mismatch"

    # Vimshottari
    moon_p = chart.planets[PlanetName.MOON]
    dashas = calculate_vimshottari(moon_p.nakshatra.lord, moon_p.nakshatra.degree_in_nakshatra, chart.julian_day_ut)
    expected_dashas = golden["vimshottari_antardashas"]
    month_tolerance = golden["vimshottari_expected_month_tolerance"]
    
    # Collect all antardashas for comparison
    found_ads = []
    for md in dashas:
        for ad in md.sub_periods:
            start_str = ad.start_date[:7]
            end_str = ad.end_date[:7]
            found_ads.append([md.lord.value, ad.lord.value, start_str, end_str])
            
    for expected_ad in expected_dashas:
        # Find matching MD and AD lord
        md_lord, ad_lord, exp_start, exp_end = expected_ad
        
        match = None
        for ad in found_ads:
            if ad[0] == md_lord and ad[1] == ad_lord:
                match = ad
                break
                
        assert match is not None, f"Antardasha {md_lord}-{ad_lord} not found"
        
        # Check dates (simple string compare might not be enough due to month tolerance, but let's see how close they are)
        exp_start_y, exp_start_m = map(int, exp_start.split('-'))
        exp_end_y, exp_end_m = map(int, exp_end.split('-'))
        
        act_start_y, act_start_m = map(int, match[2].split('-'))
        act_end_y, act_end_m = map(int, match[3].split('-'))
        
        start_diff_months = abs((act_start_y - exp_start_y) * 12 + (act_start_m - exp_start_m))
        end_diff_months = abs((act_end_y - exp_end_y) * 12 + (act_end_m - exp_end_m))
        
        assert start_diff_months <= month_tolerance, f"Antardasha {md_lord}-{ad_lord} start date mismatch: {match[2]} vs {exp_start}"
        assert end_diff_months <= month_tolerance, f"Antardasha {md_lord}-{ad_lord} end date mismatch: {match[3]} vs {exp_end}"

    # Panchang
    sun_lon = chart.planets[PlanetName.SUN].norm_degree
    moon_lon = chart.planets[PlanetName.MOON].norm_degree
    panchang = get_panchang(sun_lon, moon_lon, chart.julian_day_ut, chart.tz_offset_hours)
    expected_panchang = golden["panchang"]
    assert panchang["weekday"] == expected_panchang["weekday"], "Weekday mismatch"
    assert panchang["tithi"].startswith(expected_panchang["tithi"].split(' ')[0]), f"Tithi mismatch: {panchang['tithi']} vs {expected_panchang['tithi']}"
    assert panchang["yoga"] == expected_panchang["yoga"], "Yoga mismatch"
    assert panchang["karana"] == expected_panchang["karana"], "Karana mismatch"
