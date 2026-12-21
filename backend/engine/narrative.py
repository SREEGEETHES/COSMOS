import json
import os
from backend.engine.models import ChartData

class RuleEngine:
    def __init__(self, kb_path: str = None):
        if kb_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            kb_path = os.path.join(base_dir, "kb", "rules.json")
            
        with open(kb_path, "r", encoding="utf-8") as f:
            self.rules = json.load(f)
            
    def get_narrative(self, chart: ChartData, lang: str = "en") -> list:
        narratives = []
        for rule in self.rules:
            if self._evaluate_condition(rule["condition"], chart):
                narratives.append({
                    "rule_id": rule["rule_id"],
                    "source": rule["source"],
                    "text": rule.get(lang, rule.get("en"))
                })
        return narratives
        
    def _evaluate_condition(self, condition: dict, chart: ChartData) -> bool:
        cond_type = condition.get("type")
        
        if cond_type == "planet_in_house":
            planet_name = condition["planet"]
            target_house = condition["house"]
            
            # Find planet's house relative to ascendant
            from backend.engine.astrology import get_house_distance
            for p in chart.planets.values():
                if p.name.value == planet_name:
                    house = get_house_distance(chart.ascendant.rasi_num, p.rasi_num)
                    if house == target_house:
                        return True
                        
        elif cond_type == "planet_present":
            # This is a generic condition that is always true if the planet exists in the chart
            planet_name = condition["planet"]
            return any(p.name.value == planet_name for p in chart.planets.values())
            
        elif cond_type == "always_true":
            return True
            
        elif cond_type == "functional_role":
            from backend.engine.roles import get_functional_roles
            roles = get_functional_roles(chart.ascendant.rasi_num)
            role_type = condition["role"]
            planet_name = condition["planet"]
            
            if role_type == "Yogakaraka":
                return any(p.value == planet_name for p in roles["Yogakarakas"])
            elif role_type == "Maraka":
                return any(p.value == planet_name for p in roles["Marakas"])
            elif role_type == "Badhakesh":
                return roles["Badhakesh"].value == planet_name
                
        elif cond_type == "chara_karaka":
            from backend.engine.astrology import get_chara_karakas
            karakas = get_chara_karakas(chart.planets)
            p = karakas.get(condition["karaka"])
            if p and hasattr(p, "value"):
                return p.value == condition["planet"]
            return False
            
        return False
