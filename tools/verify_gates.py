import random
import datetime
import json
import os
import swisseph as swe
from zoneinfo import ZoneInfo
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart, RASI_NAMES
from backend.engine.dasha import calculate_vimshottari
from backend.engine.astrology import get_chara_karakas
from backend.engine.roles import get_functional_roles

# A second independent method to compute things:
def get_independent_pyswisseph(year, month, day, hour, minute, lat, lon, tz_str):
    if tz_str == "UTC":
        zone = datetime.timezone.utc
    else:
        zone = ZoneInfo(tz_str)
    dt = datetime.datetime(year, month, day, hour, minute, tzinfo=zone)
    dt_utc = dt.astimezone(datetime.timezone.utc)
    
    # Calculate Julian Day
    y, m, d = dt_utc.year, dt_utc.month, dt_utc.day
    h = dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
    jd = swe.julday(y, m, d, h)
    
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    
    planets = {}
    planet_map = {
        "Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS,
        "Mercury": swe.MERCURY, "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS, "Saturn": swe.SATURN,
        "Rahu": swe.TRUE_NODE
    }
    
    for name, pl in planet_map.items():
        res, ret = swe.calc_ut(jd, pl, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
        planets[name] = res[0]
        
    res, ret = swe.calc_ut(jd, swe.TRUE_NODE, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
    planets["Ketu"] = (res[0] + 180) % 360
    
    # Lagna
    res, ret = swe.houses_ex(jd, lat, lon, b'W', swe.FLG_SIDEREAL)
    asc = ret[0]
    planets["Ascendant"] = asc
    
    return planets

def append_issue(issue):
    print(f"ISSUE: {issue}")
    with open("QA_ISSUES.md", "a") as f:
        f.write(f"\n- **Discrepancy Found**: {issue}\n")

def check_discrepancy():
    issues = []
    
    # Generate 5 random charts for detailed invariant/cross-checks
    for i in range(5):
        y = random.randint(1900, 2050)
        m = random.randint(1, 12)
        d = random.randint(1, 28)
        h = random.randint(0, 23)
        min_ = random.randint(0, 59)
        lat = random.uniform(-60, 60)
        lon = random.uniform(-180, 180)
        tz_str = "UTC"
        
        try:
            birth = BirthData(name=f"Random_{i}", year=y, month=m, day=d, hour=h, minute=min_, lat=lat, lon=lon, tz_str=tz_str)
            chart = generate_chart(birth)
            
            # G2 Cross-check
            indep_pl = get_independent_pyswisseph(y, m, d, h, min_, lat, lon, tz_str)
            
            for p_name, p_data in chart.planets.items():
                indep_pos = indep_pl[p_name.value]
                diff = abs(p_data.norm_degree - indep_pos)
                if diff > 359: diff = 360 - diff
                if diff > 0.05:
                    append_issue(f"G2 Mismatch >0.05 for {p_name} in {birth.name}: {y}-{m}-{d} {h}:{min_} UTC. Expected ~{indep_pos}, got {p_data.norm_degree}. Cause: possible rounding or ephemeris flags.")
            
            # Ascendant cross-check
            indep_asc = indep_pl["Ascendant"]
            diff = abs(chart.ascendant.norm_degree - indep_asc)
            if diff > 359: diff = 360 - diff
            if diff > 0.05:
                append_issue(f"G2 Mismatch >0.05 for Lagna in {birth.name}. Expected ~{indep_asc}, got {chart.ascendant.norm_degree}.")
            
            # G3 Invariants
            # Ketu = Rahu + 180
            r = chart.planets[PlanetName.RAHU].norm_degree
            k = chart.planets[PlanetName.KETU].norm_degree
            diff = abs((r + 180) % 360 - k)
            if diff > 0.001:
                append_issue(f"G3 Invariant failed: Ketu ({k}) != Rahu + 180 ({(r+180)%360}) in {birth.name}.")
                
            # Nakshatra checks
            # Navamsa mapping checks
            for p_name, p_data in chart.planets.items():
                expected_rasi = RASI_NAMES[int(p_data.norm_degree / 30)]
                if p_data.rasi != expected_rasi:
                    append_issue(f"G3 Rasi mapping mismatch for {p_name} in {birth.name}: {p_data.norm_degree}° -> expected {expected_rasi}, got {p_data.rasi}")
                    
                nak_idx = int(p_data.norm_degree / (360/27))
                pada = int((p_data.norm_degree % (360/27)) / (360/108)) + 1
                if p_data.nakshatra.pada != pada:
                    append_issue(f"G3 Pada mismatch for {p_name} in {birth.name}: degree {p_data.norm_degree} expected pada {pada}, got {p_data.nakshatra.pada}")
                
                # Check navamsa mapping rigorously
                expected_rasi_idx = int(p_data.norm_degree / 30)
                element = expected_rasi_idx % 4
                # 0: Fire -> Aries (0)
                # 1: Earth -> Capricorn (9)
                # 2: Air -> Libra (6)
                # 3: Water -> Cancer (3)
                start_navamsa = [0, 9, 6, 3][element]
                
                navamsa_part = int((p_data.norm_degree % 30) / (30/9))
                expected_nav_rasi_idx = (start_navamsa + navamsa_part) % 12
                
                if p_data.navamsa_rasi_num - 1 != expected_nav_rasi_idx:
                    append_issue(f"G3 Navamsa mismatch for {p_name} in {birth.name}: degree {p_data.norm_degree} expected navamsa idx {expected_nav_rasi_idx}, got {p_data.navamsa_rasi_num - 1}")
            
            # Vimshottari checks
            moon = chart.planets[PlanetName.MOON]
            dasha = calculate_vimshottari(moon.nakshatra.lord, moon.nakshatra.degree_in_nakshatra, chart.julian_day_ut)
            total_days = 0
            for md in dasha:
                total_days += (md.end_jd - md.start_jd)
                
            from backend.engine.dasha import DASHA_YEARS
            total_nak_len = 360.0 / 27.0
            fraction_passed = moon.nakshatra.degree_in_nakshatra / total_nak_len
            first_lord_total_years = DASHA_YEARS[moon.nakshatra.lord]
            elapsed_years = first_lord_total_years * fraction_passed
            expected_days = (120 - elapsed_years) * 365.2425
            
            if abs(total_days - expected_days) > 50: # leeway for leap years and rounding
                append_issue(f"G3 Dasha lengths sum failed in {birth.name}: got {total_days} days instead of ~{expected_days}.")
                
            # Aspect checks
            from backend.engine.astrology import check_aspect
            
            # Sun in any sign should aspect the 7th
            sun = chart.planets[PlanetName.SUN]
            seventh = (sun.rasi_num - 1 + 6) % 12 + 1
            if not check_aspect(sun, seventh):
                append_issue(f"G3 Aspect failed: Sun in {sun.rasi_num} does not aspect {seventh} in {birth.name}")
                
            mars = chart.planets[PlanetName.MARS]
            if not check_aspect(mars, (mars.rasi_num - 1 + 3) % 12 + 1) or not check_aspect(mars, (mars.rasi_num - 1 + 7) % 12 + 1):
                append_issue(f"G3 Aspect failed: Mars special aspects missing in {birth.name}")
                
            jup = chart.planets[PlanetName.JUPITER]
            if not check_aspect(jup, (jup.rasi_num - 1 + 4) % 12 + 1) or not check_aspect(jup, (jup.rasi_num - 1 + 8) % 12 + 1):
                append_issue(f"G3 Aspect failed: Jupiter special aspects missing in {birth.name}")
                
            sat = chart.planets[PlanetName.SATURN]
            if not check_aspect(sat, (sat.rasi_num - 1 + 2) % 12 + 1) or not check_aspect(sat, (sat.rasi_num - 1 + 9) % 12 + 1):
                append_issue(f"G3 Aspect failed: Saturn special aspects missing in {birth.name}")
                
            rahu = chart.planets[PlanetName.RAHU]
            if not check_aspect(rahu, (rahu.rasi_num - 1 + 4) % 12 + 1) or not check_aspect(rahu, (rahu.rasi_num - 1 + 8) % 12 + 1):
                append_issue(f"G3 Aspect failed: Rahu special aspects missing in {birth.name}")
            ck = get_chara_karakas(chart.planets)
            ck_degrees = []
            for role, planet in ck.items():
                if planet: # Darakaraka etc
                    deg_in_sign = chart.planets[planet].degree_in_rasi
                    ck_degrees.append(deg_in_sign)
            
            # Chara Karakas ordered by degree
            ck = get_chara_karakas(chart.planets)
            ck_degrees = []
            for role, planet in ck.items():
                if planet: # Darakaraka etc
                    deg_in_sign = chart.planets[planet].degree_in_rasi
                    ck_degrees.append(deg_in_sign)
            
            if ck_degrees != sorted(ck_degrees, reverse=True):
                append_issue(f"G3 Chara karakas not strictly ordered by degree in {birth.name}: {ck} -> {ck_degrees}")

        except Exception as e:
            import traceback
            traceback.print_exc()
            append_issue(f"Exception for random chart {y}-{m}-{d} {h}:{min_}: {str(e)}")

    print("Done checking random samples.")

    # Property test over 1,000 random births (G5)
    print("Running G5 property tests over 1000 births...")
    errors = 0
    for i in range(1000):
        y = random.randint(1900, 2050)
        m = random.randint(1, 12)
        d = random.randint(1, 28)
        h = random.randint(0, 23)
        min_ = random.randint(0, 59)
        lat = random.uniform(-60, 60)
        lon = random.uniform(-180, 180)
        tz_str = "UTC"
        try:
            b = BirthData(name="test", year=y, month=m, day=d, hour=h, minute=min_, lat=lat, lon=lon, tz_str=tz_str)
            c = generate_chart(b)
            moon = c.planets[PlanetName.MOON]
            calculate_vimshottari(moon.nakshatra.lord, moon.nakshatra.degree_in_nakshatra, c.julian_day_ut)
            get_functional_roles(c.ascendant.rasi_num)
            # check NaNs
            if any(p.norm_degree != p.norm_degree for p in c.planets.values()):
                raise ValueError("NaN found in planet degrees")
        except Exception as e:
            errors += 1
            if errors <= 5:
                append_issue(f"G5 Exception in 1000 property test on input {y}-{m}-{d} {lat},{lon}: {e}")
            
    if errors > 0:
        append_issue(f"G5 Failed: {errors}/1000 charts threw exceptions.")
    else:
        print("G5 1000 charts test passed.")
        
    # Write a golden fixture
    try:
        y, m, d, h, min_, lat, lon, tz_str = 1990, 5, 15, 14, 30, 28.6139, 77.2090, "UTC"
        b = BirthData(name="IndependentFixture1", year=y, month=m, day=d, hour=h, minute=min_, lat=lat, lon=lon, tz_str=tz_str)
        c = generate_chart(b)
        indep = get_independent_pyswisseph(y, m, d, h, min_, lat, lon, tz_str)
        golden_data = {
            "input": {
                "name": "IndependentFixture1",
                "year": y, "month": m, "day": d, "hour": h, "minute": min_, "lat": lat, "lon": lon, "tz_str": tz_str
            },
            "planets": indep
        }
        os.makedirs("tests/fixtures/golden", exist_ok=True)
        with open("tests/fixtures/golden/sample1.json", "w") as f:
            json.dump(golden_data, f, indent=2)
        print("Wrote tests/fixtures/golden/sample1.json via independent method.")
    except Exception as e:
        print(f"Failed to write fixture: {e}")

if __name__ == "__main__":
    check_discrepancy()
