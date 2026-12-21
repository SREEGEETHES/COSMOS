from backend.engine.models import PlanetName
from typing import List, Dict

def compute_timing_score(
    md_lord: PlanetName, 
    ad_lord: PlanetName, 
    md_lord_roles: list, # "Yogakaraka", "Maraka", "Badhaka"
    ad_lord_roles: list,
    md_lord_dignity: str, 
    ad_lord_dignity: str, 
    md_lord_house: int, 
    ad_lord_house: int,
    md_ad_relationship: str # e.g. "Friend"
) -> int:
    """
    Computes a score for the MD/AD period.
    Positive score -> Push (GREEN)
    Neutral score -> Steady (AMBER)
    Negative score -> Slow (RED)
    """
    score = 0
    
    # Dignity points
    dignity_scores = {
        "Exalted": 3,
        "Moolatrikona": 2,
        "Own": 2,
        "Great Friend": 1,
        "Friend": 1,
        "Neutral": 0,
        "Enemy": -1,
        "Great Enemy": -2,
        "Debilitated": -3
    }
    score += dignity_scores.get(md_lord_dignity, 0)
    score += dignity_scores.get(ad_lord_dignity, 0)
    
    # House placement
    kendras_trikonas = [1, 4, 5, 7, 9, 10]
    dusthanas = [6, 8, 12]
    
    if md_lord_house in kendras_trikonas: score += 2
    if ad_lord_house in kendras_trikonas: score += 1
    if md_lord_house in dusthanas: score -= 2
    if ad_lord_house in dusthanas: score -= 1
    
    # Functional Roles
    if "Yogakaraka" in md_lord_roles: score += 3
    if "Yogakaraka" in ad_lord_roles: score += 2
    if "Maraka" in md_lord_roles: score -= 2
    if "Maraka" in ad_lord_roles: score -= 1
    if "Badhaka" in md_lord_roles: score -= 2
    if "Badhaka" in ad_lord_roles: score -= 1
    
    # Relationship between lords
    if md_ad_relationship in ["Great Friend", "Friend"]:
        score += 1
    elif md_ad_relationship in ["Enemy", "Great Enemy"]:
        score -= 1
        
    return score

def get_period_color(score: int) -> str:
    if score >= 3:
        return "GREEN"
    elif score <= -2:
        return "RED"
    else:
        return "AMBER"
