import pytest
from backend.engine.models import PlanetName
from backend.engine.timing import compute_timing_score, get_period_color
from backend.engine.transit import check_sade_sati

def test_timing_score():
    score = compute_timing_score(
        md_lord=PlanetName.SATURN,
        ad_lord=PlanetName.VENUS,
        md_lord_roles=["Yogakaraka"], # +3
        ad_lord_roles=[],
        md_lord_dignity="Exalted", # +3
        ad_lord_dignity="Own", # +2
        md_lord_house=10, # +2
        ad_lord_house=9, # +1
        md_ad_relationship="Great Friend" # +1
    )
    # Score should be 3+3+2+2+1+1 = 12 -> Push (GREEN)
    assert score == 12
    assert get_period_color(score) == "GREEN"

def test_sade_sati():
    # Moon in Capricorn (10). Saturn in Sagittarius (9) -> Sade sati (12th from Moon)
    assert check_sade_sati(10, 9) is True
    # Moon in Capricorn (10). Saturn in Capricorn (10) -> Sade sati (1st from Moon)
    assert check_sade_sati(10, 10) is True
    # Moon in Capricorn (10). Saturn in Aquarius (11) -> Sade sati (2nd from Moon)
    assert check_sade_sati(10, 11) is True
    # Moon in Capricorn (10). Saturn in Pisces (12) -> No Sade Sati (3rd from Moon)
    assert check_sade_sati(10, 12) is False
