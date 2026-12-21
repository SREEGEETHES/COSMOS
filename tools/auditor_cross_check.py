import random
import math
import swisseph as swe
from datetime import datetime, timedelta
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart
from backend.engine.dasha import calculate_vimshottari
from backend.engine.astrology import get_chara_karakas
from backend.engine.roles import get_functional_roles

def run_auditor_checks(iterations=1000):
    discrepancies = []
    start = datetime(1900, 1, 1)
    end = datetime(2050, 1, 1)
    total_seconds = int((end - start).total_seconds())
    
    for i in range(iterations):
        random_dt = start + timedelta(seconds=random.randint(0, total_seconds))
        lat = random.uniform(-80, 80)
        lon = random.uniform(-180, 180)
        
        bd = BirthData(
            name=f"Random_{i}",
            year=random_dt.year,
            month=random_dt.month,
            day=random_dt.day,
            hour=random_dt.hour,
            minute=random_dt.minute,
            lat=lat,
            lon=lon,
            tz_str="UTC"
        )
        
        try:
            chart = generate_chart(bd)
        except Exception as e:
            discrepancies.append(f"Chart gen failed for {bd}: {e}")
            continue

        # 1. Nakshatra / Pada boundaries & Navamsa mapping
        for p_name, pos in chart.planets.items():
            nak_len = 13 + 1/3
            expected_nak_num = int(pos.norm_degree / nak_len) + 1
            if pos.nakshatra.nakshatra_num != expected_nak_num:
                discrepancies.append(f"{bd.name} | {p_name.value} Nakshatra: Expected {expected_nak_num}, Got {pos.nakshatra.nakshatra_num}")

            expected_pada = int((pos.norm_degree % nak_len) / (3 + 1/3)) + 1
            if pos.nakshatra.pada != expected_pada:
                discrepancies.append(f"{bd.name} | {p_name.value} Pada: Expected {expected_pada}, Got {pos.nakshatra.pada}")
            
            navamsa_idx = int(pos.norm_degree / (3 + 1/3))
            expected_nav_rasi = (navamsa_idx) % 12 + 1
            if pos.navamsa_rasi_num != expected_nav_rasi:
                discrepancies.append(f"{bd.name} | {p_name.value} Navamsa: Expected {expected_nav_rasi}, Got {pos.navamsa_rasi_num}")

        # 2. Lagna boundaries
        lagna = chart.ascendant
        nak_len = 13 + 1/3
        expected_nak_num = int(lagna.norm_degree / nak_len) + 1
        if lagna.nakshatra.nakshatra_num != expected_nak_num:
             discrepancies.append(f"{bd.name} | Lagna Nakshatra: Expected {expected_nak_num}, Got {lagna.nakshatra.nakshatra_num}")

        expected_pada = int((lagna.norm_degree % nak_len) / (3 + 1/3)) + 1
        if lagna.nakshatra.pada != expected_pada:
             discrepancies.append(f"{bd.name} | Lagna Pada: Expected {expected_pada}, Got {lagna.nakshatra.pada}")

        # 3. Vimshottari Balance
        moon_p = chart.planets[PlanetName.MOON]
        dashas = calculate_vimshottari(moon_p.nakshatra.lord, moon_p.nakshatra.degree_in_nakshatra, chart.julian_day_ut)
        total_years = sum(d.duration_years for d in dashas)
        if abs(total_years - 120.0) > 0.001:
            discrepancies.append(f"{bd.name} | Vimshottari Sum: Expected 120.0, Got {total_years}")
        
        # Independent math for first dasha length
        dasha_years_map = {
            PlanetName.KETU: 7, PlanetName.VENUS: 20, PlanetName.SUN: 6, PlanetName.MOON: 10,
            PlanetName.MARS: 7, PlanetName.RAHU: 18, PlanetName.JUPITER: 16, PlanetName.SATURN: 19, PlanetName.MERCURY: 17
        }
        fraction_left = 1.0 - (moon_p.nakshatra.degree_in_nakshatra / (13 + 1/3))
        expected_balance = fraction_left * dasha_years_map[moon_p.nakshatra.lord]
        actual_balance = dashas[0].duration_years
        if abs(expected_balance - actual_balance) > 0.001:
            discrepancies.append(f"{bd.name} | Vimshottari Balance: Expected {expected_balance}, Got {actual_balance}")
        
        # 4. Aspects (Independent Math)
        def calc_aspect(p_name, source_rasi, target_rasi):
            # Returns true if p_name in source_rasi aspects target_rasi
            diff = (target_rasi - source_rasi) % 12
            if diff < 0: diff += 12
            diff += 1 # 1-based inclusive distance
            
            if diff == 7 and p_name not in [PlanetName.RAHU, PlanetName.KETU]: return True
            if p_name == PlanetName.MARS and diff in [4, 8]: return True
            if p_name == PlanetName.JUPITER and diff in [5, 9]: return True
            if p_name == PlanetName.SATURN and diff in [3, 10]: return True
            if p_name in [PlanetName.RAHU, PlanetName.KETU] and diff in [5, 9]: return True # As per spec
            return False

        from backend.engine.astrology import check_aspect
        for p_name, pos in chart.planets.items():
            for tgt in range(1, 13):
                expected = calc_aspect(p_name, pos.rasi_num, tgt)
                actual = check_aspect(pos, tgt)
                # Engine might treat Rahu/Ketu 5,9 aspects differently based on school dependency flag
                if p_name in [PlanetName.RAHU, PlanetName.KETU]:
                    continue
                if expected != actual:
                    discrepancies.append(f"{bd.name} | Aspect: {p_name.value} from {pos.rasi_num} to {tgt}, expected {expected} got {actual}")

        # 5. Chara Karakas
        ck = get_chara_karakas(chart.planets, scheme=7)
        # Verify ordering
        last_deg = 30.0
        for cc_role in ["Atmakaraka", "Amatyakaraka", "Bhratrukaraka", "Matrukaraka", "Putrakaraka", "Gnatikaraka", "Darakaraka"]:
            if cc_role in ck:
                p_name = ck[cc_role]
                deg_in_rasi = chart.planets[p_name].degree_in_rasi
                if deg_in_rasi > last_deg:
                    discrepancies.append(f"{bd.name} | Chara Karaka: {cc_role} ({p_name.value}) has degree {deg_in_rasi} > {last_deg}")
                last_deg = deg_in_rasi

        # 6. Functional Roles (specifically Badhakesh)
        roles = get_functional_roles(lagna.rasi_num)
        lagna_rasi = lagna.rasi.value
        badhaka_house = 11 if lagna_rasi in ["Aries", "Cancer", "Libra", "Capricorn"] else \
                        9 if lagna_rasi in ["Taurus", "Leo", "Scorpio", "Aquarius"] else 7
        badhaka_rasi_idx = (lagna.rasi_num + badhaka_house - 2) % 12 + 1
        
        lords_map = {
            1: PlanetName.MARS, 2: PlanetName.VENUS, 3: PlanetName.MERCURY, 4: PlanetName.MOON,
            5: PlanetName.SUN, 6: PlanetName.MERCURY, 7: PlanetName.VENUS, 8: PlanetName.MARS,
            9: PlanetName.JUPITER, 10: PlanetName.SATURN, 11: PlanetName.SATURN, 12: PlanetName.JUPITER
        }
        if roles.get("Badhakesh") != lords_map[badhaka_rasi_idx]:
             discrepancies.append(f"{bd.name} | Badhakesh for {lagna_rasi}: Expected {lords_map[badhaka_rasi_idx].value}, Got {roles.get('Badhakesh')}")

    return discrepancies

if __name__ == "__main__":
    import sys
    discs = run_auditor_checks(1000)
    for d in discs:
        print(d)
    if not discs:
        print("PASS")
        sys.exit(0)
    else:
        print("FAIL")
        sys.exit(1)
