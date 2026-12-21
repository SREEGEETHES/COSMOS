from backend.engine.arudha import get_arudha_lagna

def test_arudha_lagna():
    # Lagna in Aries (1). Lord Mars in Gemini (3). Dist = 3.
    # 3 from Gemini = Leo (5).
    assert get_arudha_lagna(1, 3) == 5
    
    # Lagna in Aries (1). Lord Mars in Aries (1). Dist = 1.
    # 1 from Aries = Aries (1). Exception applies -> 10th from Aries = Capricorn (10).
    assert get_arudha_lagna(1, 1) == 10
    
    # Lagna in Aries (1). Lord Mars in Cancer (4). Dist = 4.
    # 4 from Cancer = Libra (7). Exception applies -> 4th from Aries = Cancer (4).
    assert get_arudha_lagna(1, 4) == 4
    
    # Lagna in Gemini (3). Lord Mercury in Sagittarius (9). Dist = 7.
    # 7 from Sagittarius = Gemini (3). Exception applies -> 10th from Gemini = Pisces (12).
    # Wait, distance is 7. 3 to 9 is 7. 9 to 3 is 7. AL = 3. 
    # AL falls in 1st. So AL -> 10th from Lagna = Pisces (12).
    assert get_arudha_lagna(3, 9) == 12
