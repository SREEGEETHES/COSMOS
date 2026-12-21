import pytest
import random
from backend.engine.models import BirthData, PlanetName
from backend.engine.core import generate_chart
from backend.engine.dasha import calculate_vimshottari
from backend.engine.roles import get_functional_roles

def test_property_random_births():
    random.seed(42) # For reproducibility
    
    # Let's generate 1000 random births
    for _ in range(1000):
        year = random.randint(1900, 2050)
        month = random.randint(1, 12)
        
        # Max days in month
        if month in [1, 3, 5, 7, 8, 10, 12]:
            max_day = 31
        elif month in [4, 6, 9, 11]:
            max_day = 30
        else:
            # Leap year logic
            is_leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
            max_day = 29 if is_leap else 28
            
        day = random.randint(1, max_day)
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        
        # Random latitude between -80 and +80 (avoid extreme poles for standard ascendant logic)
        lat = random.uniform(-80.0, 80.0)
        lon = random.uniform(-180.0, 180.0)
        
        birth = BirthData(
            name=f"Random_{year}_{month}_{day}",
            year=year,
            month=month,
            day=day,
            hour=hour,
            minute=minute,
            second=second,
            lat=lat,
            lon=lon
        )
        
        try:
            # 1. Generate chart (ephemeris, basic positions)
            chart = generate_chart(birth)
            
            # 2. Check no NaNs
            assert not any(v != v for v in [chart.ayanamsa, chart.julian_day_ut, chart.tz_offset_hours]), "NaN found in chart scalar properties"
            assert not any(p.norm_degree != p.norm_degree for p in chart.planets.values()), "NaN found in planet longitudes"
            
            # 3. Vimshottari total duration should be exactly 120 years
            moon_p = chart.planets[PlanetName.MOON]
            dashas = calculate_vimshottari(moon_p.nakshatra.lord, moon_p.nakshatra.degree_in_nakshatra, chart.julian_day_ut)
            total_years = sum(d.duration_years for d in dashas)
            assert abs(total_years - 120.0) < 0.01, f"Vimshottari sum != 120: {total_years}"
            
            # 4. Functional roles computation
            roles = get_functional_roles(chart.ascendant.rasi_num)
            assert "Yogakaraka" in roles or len(roles) > 0, "Failed to compute functional roles"
            
            # 5. Ketu = Rahu + 180 (within tolerance)
            rahu_deg = chart.planets[PlanetName.RAHU].norm_degree
            ketu_deg = chart.planets[PlanetName.KETU].norm_degree
            assert abs((rahu_deg + 180) % 360 - ketu_deg) < 0.001, "Ketu is not 180 degrees from Rahu"
            
            # 6. House uniqueness
            # The equal house cusps or whole sign should have 12 unique cusps/houses
            assert len(chart.houses) >= 12, "Less than 12 houses computed"
            
        except Exception as e:
            pytest.fail(f"Exception for {birth}: {e}")
