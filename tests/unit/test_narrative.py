from backend.engine.narrative import RuleEngine
from backend.engine.models import BirthData
from backend.engine.core import generate_chart

def test_rule_engine():
    engine = RuleEngine()
    
    # Needs a chart where Sun is in 1st house or Moon in 4th to trigger.
    # 2000-01-01 12:00 UT -> Lagna = Pisces. Sun = Sagittarius (10th). Moon = Libra (8th).
    # Let's create a specific chart or just test the logic with a chart where we know the placement.
    # April 15, 1990 at 6:00 AM in Delhi -> Aries Lagna, Sun in Aries (1st house).
    
    birth = BirthData(
        name="Test",
        year=1990,
        month=4,
        day=15,
        hour=6,
        minute=0,
        lat=28.6139,
        lon=77.2090
    )
    chart = generate_chart(birth)
    
    # Check if Sun is in 1st house.
    # Ascendant Rasi = Aries (1). Sun Rasi = Aries (1).
    assert chart.ascendant.rasi_num == chart.planets["Sun"].rasi_num
    
    narrative_en = engine.get_narrative(chart, "en")
    assert any(n["rule_id"] == "KB_PLANET_IN_HOUSE_SUN_1" for n in narrative_en)
    
    narrative_ta = engine.get_narrative(chart, "ta")
    text = next(n["text"] for n in narrative_ta if n["rule_id"] == "KB_PLANET_IN_HOUSE_SUN_1")
    assert "லக்னத்தில்" not in text # I'll just check if it's string. Oh wait, my auto generator generated "1-ம் வீட்டில் சூரியன்". 
    assert "1-ம் வீட்டில்" in text
