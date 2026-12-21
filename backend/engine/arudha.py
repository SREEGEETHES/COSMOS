from backend.engine.roles import get_lord_of_house

def get_house_distance(from_rasi: int, to_rasi: int) -> int:
    dist = to_rasi - from_rasi + 1
    if dist <= 0:
        dist += 12
    return dist

def get_arudha_lagna(lagna_rasi_num: int, lagna_lord_rasi_num: int) -> int:
    """
    Computes Arudha Lagna (AL).
    Returns Rasi num of AL.
    """
    dist = get_house_distance(lagna_rasi_num, lagna_lord_rasi_num)
    
    # Same number of houses from the lord
    al_rasi = lagna_lord_rasi_num + dist - 1
    if al_rasi > 12:
        al_rasi -= 12
        
    # Exception rules
    # If AL falls in 1st house from Lagna -> it becomes 10th
    if al_rasi == lagna_rasi_num:
        al_rasi = lagna_rasi_num + 10 - 1
    # If AL falls in 7th house from Lagna -> it becomes 4th
    elif get_house_distance(lagna_rasi_num, al_rasi) == 7:
        al_rasi = lagna_rasi_num + 4 - 1
        
    if al_rasi > 12:
        al_rasi -= 12
        
    return al_rasi
