import random
import math
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart, calculate_nakshatra
from backend.engine.dasha import calculate_vimshottari

def test_random_charts():
    errors = []
    for i in range(1000):
        year = random.randint(1900, 2050)
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        lat = random.uniform(-60, 60)
        lon = random.uniform(-180, 180)
        
        try:
            birth = BirthData(
                name=f"Test{i}",
                year=year,
                month=month,
                day=day,
                hour=hour,
                minute=minute,
                lat=lat,
                lon=lon,
                tz_str="UTC"
            )
            chart = generate_chart(birth)
            
            # 1. Ketu = Rahu + 180
            r = chart.planets[PlanetName.RAHU].norm_degree
            k = chart.planets[PlanetName.KETU].norm_degree
            if abs((r + 180) % 360 - k) > 0.001:
                errors.append(f"Chart {i}: Ketu ({k}) != Rahu ({r}) + 180")
                
            # 2. Houses 1..12 unique
            if len(chart.houses) != 12:
                errors.append(f"Chart {i}: Houses length {len(chart.houses)} != 12")
                
            # 3. Nakshatra boundaries
            for p_name, p_data in chart.planets.items():
                nak = calculate_nakshatra(p_data.norm_degree)
                if nak.nakshatra_num < 1 or nak.nakshatra_num > 27:
                    errors.append(f"Chart {i}: Invalid nakshatra num {nak.nakshatra_num}")
                if nak.pada < 1 or nak.pada > 4:
                    errors.append(f"Chart {i}: Invalid pada {nak.pada}")
                    
            # 4. Vimshottari balance
            moon = chart.planets[PlanetName.MOON]
            dashas = calculate_vimshottari(moon.nakshatra.lord, moon.nakshatra.degree_in_nakshatra, chart.julian_day_ut)
            total_years = sum(d.duration_years for d in dashas)
            
            # The generated sequence is remaining years, so total + passed = 120
            from backend.engine.dasha import DASHA_YEARS
            total_nak_len = 360.0 / 27.0
            fraction_passed = moon.nakshatra.degree_in_nakshatra / total_nak_len
            passed_years = fraction_passed * DASHA_YEARS[moon.nakshatra.lord]
            
            if abs(total_years + passed_years - 120.0) > 0.001:
                errors.append(f"Chart {i}: Total dasha years {total_years} + passed {passed_years} != 120")
                
            # 5. Chara Karakas
            from backend.engine.astrology import get_chara_karakas
            ck = get_chara_karakas(chart.planets)
            if len(ck) != 7:
                errors.append(f"Chart {i}: Chara karakas length {len(ck)} != 7")
            # Check order by degree_in_rasi descending
            prev_deg = 30.0
            for role, p_name in ck.items():
                deg = chart.planets[p_name].degree_in_rasi
                if deg > prev_deg + 0.0001: # allow tiny float diff
                    errors.append(f"Chart {i}: Chara karakas not ordered correctly: {role} {p_name} {deg} > {prev_deg}")
                prev_deg = deg
                
        except Exception as e:
            errors.append(f"Chart {i} Exception: {str(e)}")
            
    if errors:
        print(f"Found {len(errors)} errors:")
        for e in errors[:20]:
            print(e)
    else:
        print("All 1000 random charts passed invariants.")

if __name__ == "__main__":
    test_random_charts()
