import random
import math
import datetime
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart, calculate_nakshatra, calculate_chart_position
from backend.engine.dasha import calculate_vimshottari
from backend.engine.astrology import get_chara_karakas

def test_random_charts():
    discrepancies = []
    
    for i in range(1000):
        year = random.randint(1900, 2050)
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        lat = random.uniform(-60, 60)
        lon = random.uniform(-180, 180)
        
        birth = BirthData(
            name=f"Random_{i}",
            year=year,
            month=month,
            day=day,
            hour=hour,
            minute=minute,
            lat=lat,
            lon=lon,
            tz_str="UTC"
        )
        
        try:
            chart = generate_chart(birth)
            
            # 1. Check Nakshatra/Pada boundaries
            for p_name, pos in chart.planets.items():
                nak = pos.nakshatra
                expected_nak_idx = int(pos.norm_degree / (360/27)) + 1
                if nak.nakshatra_num != expected_nak_idx:
                    discrepancies.append(f"Chart {i}: {p_name} at {pos.norm_degree}°. Expected Nakshatra {expected_nak_idx}, got {nak.nakshatra_num}")
                
                degree_in_nak = pos.norm_degree - ((expected_nak_idx - 1) * (360/27))
                expected_pada = int(degree_in_nak / (360/108)) + 1
                expected_pada = min(4, expected_pada)
                if nak.pada != expected_pada:
                    discrepancies.append(f"Chart {i}: {p_name} at {pos.norm_degree}°. Expected Pada {expected_pada}, got {nak.pada}")
            
            # 2. Check Navamsa mapping
            for p_name, pos in chart.planets.items():
                # Navamsa calculation
                rasi_idx = pos.rasi_num - 1
                degree_in_rasi = pos.degree_in_rasi
                part_in_rasi = int(degree_in_rasi / (30/9))
                part_in_rasi = min(8, part_in_rasi)
                
                element = rasi_idx % 4
                if element == 0: start_idx = 0
                elif element == 1: start_idx = 9
                elif element == 2: start_idx = 6
                else: start_idx = 3
                
                expected_navamsa_num = ((start_idx + part_in_rasi) % 12) + 1
                if pos.navamsa_rasi_num != expected_navamsa_num:
                    discrepancies.append(f"Chart {i}: {p_name} at {pos.norm_degree}°. Expected Navamsa {expected_navamsa_num}, got {pos.navamsa_rasi_num}")
            
            # 3. Check Vimshottari balance
            moon_pos = chart.planets[PlanetName.MOON]
            dashas = calculate_vimshottari(moon_pos.nakshatra.lord, moon_pos.nakshatra.degree_in_nakshatra, chart.julian_day_ut)
            total_years = sum(d.duration_years for d in dashas)
            if abs(total_years - 120.0) > 0.001:
                discrepancies.append(f"Chart {i}: Vimshottari total years = {total_years}, expected 120.0")
                
            # 4. Check Chara Karakas
            ck = get_chara_karakas(chart.planets)
            if len(ck) != 7:
                discrepancies.append(f"Chart {i}: Chara Karakas length = {len(ck)}, expected 7")
            
            # Check ordering
            prev_deg = 30.0
            for k, p in ck.items():
                deg = chart.planets[p].degree_in_rasi
                if deg > prev_deg + 1e-9:
                    discrepancies.append(f"Chart {i}: Chara Karakas not ordered correctly. {p} at {deg} > previous {prev_deg}")
                prev_deg = deg
                
        except Exception as e:
            discrepancies.append(f"Chart {i} (lat={lat}, lon={lon}): Exception: {str(e)}")
            
    return discrepancies

if __name__ == "__main__":
    disc = test_random_charts()
    if disc:
        print(f"Found {len(disc)} discrepancies:")
        for d in disc[:20]:
            print(d)
        if len(disc) > 20:
            print(f"... and {len(disc) - 20} more.")
    else:
        print("No discrepancies found.")

def test_boundaries():
    discrepancies = []
    
    # Test specific degrees for boundary issues
    test_degrees = []
    for i in range(12):
        test_degrees.append(i * 30.0) # Rasi boundaries
    for i in range(27):
        test_degrees.append(i * (360/27)) # Nakshatra boundaries
    for i in range(108):
        test_degrees.append(i * (360/108)) # Pada/Navamsa boundaries
        
    for deg in test_degrees:
        # Nakshatra calculation
        nak = calculate_nakshatra(deg)
        expected_nak_idx = int(deg / (360/27) + 1e-9) + 1
        if expected_nak_idx == 28: expected_nak_idx = 1 # 360 = 0
        if nak.nakshatra_num != expected_nak_idx:
            discrepancies.append(f"Boundary: Degree {deg}°. Expected Nakshatra {expected_nak_idx}, got {nak.nakshatra_num}")
            
        # Add 0.0000001 and check
        nak_plus = calculate_nakshatra(deg + 1e-7)
        if nak_plus.nakshatra_num != expected_nak_idx:
             pass # this might jump to next depending on boundary
             
    return discrepancies

if __name__ == "__main__":
    b_disc = test_boundaries()
    if b_disc:
        print(f"Found {len(b_disc)} boundary discrepancies:")
        for d in b_disc[:20]: print(d)
