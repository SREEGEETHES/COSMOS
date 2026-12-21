import pytest
from backend.engine.models import PlanetName, RasiName
from backend.engine.astrology import (
    get_tatkalika_maitri, get_house_distance, check_aspect, calculate_aspect_orb
)
from backend.engine.roles import get_functional_roles, get_badhaka_house

def test_house_distance():
    assert get_house_distance(1, 1) == 1
    assert get_house_distance(1, 2) == 2
    assert get_house_distance(12, 1) == 2
    assert get_house_distance(2, 1) == 12

def test_aspects():
    from backend.engine.models import ChartPosition, NakshatraData
    
    # Mars in Aries (Rasi 1)
    mars = ChartPosition(
        name=PlanetName.MARS, norm_degree=15.0, rasi_num=1, rasi=RasiName.ARIES,
        degree_in_rasi=15.0, is_retrograde=False, navamsa_rasi_num=1, navamsa_rasi=RasiName.ARIES,
        nakshatra=NakshatraData(nakshatra_num=1, nakshatra_name="Ashwini", pada=1, lord=PlanetName.KETU, degree_in_nakshatra=0.0)
    )
    
    # Mars aspects 4, 7, 8
    assert check_aspect(mars, 4) is True  # Cancer
    assert check_aspect(mars, 7) is True  # Libra
    assert check_aspect(mars, 8) is True  # Scorpio
    assert check_aspect(mars, 5) is False # Leo

def test_aspect_orb():
    # Mars at 15 deg. Aspecting 4th house.
    # 4th house exact aspect angle = 15 + (4-1)*30 = 105 deg.
    # Planet at 108 deg. Orb should be 3 deg.
    orb = calculate_aspect_orb(15.0, 108.0, 4)
    assert abs(orb - 3.0) < 0.001

def test_functional_roles():
    # Taurus Lagna (Rasi 2)
    # 9th lord = Saturn (Capricorn is 9th from Taurus)
    # 10th lord = Saturn (Aquarius is 10th from Taurus)
    # Saturn owns a trikona (9) and kendra (10). Should be Yogakaraka.
    roles = get_functional_roles(2)
    assert PlanetName.SATURN in roles["Yogakarakas"]
    
    # Marakas: 2nd (Gemini -> Mercury), 7th (Scorpio -> Mars)
    assert PlanetName.MERCURY in roles["Marakas"]
    assert PlanetName.MARS in roles["Marakas"]
    
    # Badhaka for fixed sign (Taurus) is 9th house
    assert roles["BadhakaHouse"] == 9
    assert roles["Badhakesh"] == PlanetName.SATURN
