import pytest
from backend.engine.models import BirthData
from backend.engine.core import generate_chart
from backend.engine.prasna import evaluate_prasna

def test_prasna():
    birth = BirthData(
        name="Prasna",
        year=2023,
        month=10,
        day=5,
        hour=10,
        minute=0,
        lat=28.6139,
        lon=77.2090
    )
    chart = generate_chart(birth)
    
    # 7th house query
    res = evaluate_prasna(chart, 7)
    assert "outcome" in res
    assert "lagna_lord" in res
    assert "karya_lord" in res
