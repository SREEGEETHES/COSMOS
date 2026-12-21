import swisseph as swe
import os
import math
from typing import Dict, Tuple

class EpheAdapter:
    def __init__(self, ephe_path: str = None, use_true_node: bool = False):
        if ephe_path is None:
            # Default to ephe folder in project root
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            ephe_path = os.path.join(base_dir, "ephe")
        
        swe.set_ephe_path(ephe_path)
        
        # Mapping our enums to swisseph bodies
        self.SWE_BODIES = {
            "Sun": swe.SUN,
            "Moon": swe.MOON,
            "Mars": swe.MARS,
            "Mercury": swe.MERCURY,
            "Jupiter": swe.JUPITER,
            "Venus": swe.VENUS,
            "Saturn": swe.SATURN,
            "Rahu": swe.TRUE_NODE if use_true_node else swe.MEAN_NODE,
        }

    def set_node_type(self, use_true_node: bool):
        self.SWE_BODIES["Rahu"] = swe.TRUE_NODE if use_true_node else swe.MEAN_NODE

    def get_julian_day(self, year: int, month: int, day: int, hour_ut: float) -> float:
        """Get Julian Day for UT time"""
        return swe.julday(year, month, day, hour_ut)

    def set_ayanamsa_lahiri(self):
        """Set Lahiri Ayanamsa"""
        swe.set_sid_mode(swe.SIDM_LAHIRI)

    def get_ayanamsa(self, jd_ut: float) -> float:
        """Get ayanamsa for the given JD"""
        return swe.get_ayanamsa_ut(jd_ut)

    def get_planet_position(self, jd_ut: float, planet_name: str) -> Tuple[float, float, float]:
        """
        Returns (longitude, latitude, speed) in sidereal zodiac.
        Uses Lahiri ayanamsa.
        """
        if planet_name == "Ketu":
            # Ketu is exactly 180 degrees from Rahu
            rahu_pos = self.get_planet_position(jd_ut, "Rahu")
            ketu_lon = (rahu_pos[0] + 180.0) % 360.0
            return (ketu_lon, -rahu_pos[1], rahu_pos[2])

        swe_body = self.SWE_BODIES[planet_name]
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
        
        try:
            res, ret = swe.calc_ut(jd_ut, swe_body, flags)
        except swe.Error:
            # Fallback to Moshier
            flags = swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
            res, ret = swe.calc_ut(jd_ut, swe_body, flags)
            
        return (res[0], res[1], res[3])

    def get_sunrise_sunset(self, jd_ut: float, lat: float, lon: float) -> Tuple[float, float]:
        """Returns (sunrise_jd, sunset_jd) for the given day/location"""
        flags = swe.FLG_SWIEPH
        try:
            # Search for sunrise
            res, tret = swe.rise_trans(jd_ut, swe.SUN, swe.CALC_RISE, (lon, lat, 0), 0, 0, flags)
            sunrise_jd = tret[0]
            # Search for sunset
            res, tret = swe.rise_trans(jd_ut, swe.SUN, swe.CALC_SET, (lon, lat, 0), 0, 0, flags)
            sunset_jd = tret[0]
        except swe.Error:
            # Fallback for polar regions or missing ephemeris
            # If it's a polar issue, it might mean the Sun never rises or never sets.
            # For simplicity, return a dummy interval if it fails, but better to handle it.
            # Let's try Moshier fallback first.
            flags = swe.FLG_MOSEPH
            try:
                res, tret = swe.rise_trans(jd_ut, swe.SUN, swe.CALC_RISE, (lon, lat, 0), 0, 0, flags)
                sunrise_jd = tret[0]
                res, tret = swe.rise_trans(jd_ut, swe.SUN, swe.CALC_SET, (lon, lat, 0), 0, 0, flags)
                sunset_jd = tret[0]
            except:
                # If still fails (e.g. polar), assume 6 AM / 6 PM local as a safe astrological dummy
                # or just use JD boundaries.
                sunrise_jd = jd_ut - 0.25
                sunset_jd = jd_ut + 0.25
        return sunrise_jd, sunset_jd

    def get_houses(self, jd_ut: float, lat: float, lon: float) -> Tuple[Tuple[float, ...], Tuple[float, ...]]:
        """
        Returns (cusps, ascmc).
        For ascendant (Lagna) and equal house cusps.
        """
        flags = swe.FLG_SIDEREAL
        # 'E' for equal houses, 'P' for Placidus, 'W' for whole sign?
        # swisseph 'E' is equal houses, 'A' is equal houses from ascendant, 'W' is equal whole sign
        # Let's get ascendant using 'W' or 'E'. 'E' computes cusps starting from Ascendant.
        # Actually, we compute Whole Sign ourselves based on Ascendant sign, 
        # but we also need bhava madhya (equal houses). Let's use 'E' to get Equal houses.
        cusps, ascmc = swe.houses_ex(jd_ut, lat, lon, b'E', flags)
        return cusps, ascmc
