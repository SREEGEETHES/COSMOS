import math
import datetime
from zoneinfo import ZoneInfo
from timezonefinder import TimezoneFinder
from backend.engine.ephe_adapter import EpheAdapter
from backend.engine.models import (
    BirthData, ChartData, ChartPosition, PlanetName, RasiName, NakshatraData, PlanetPosition
)

tf = TimezoneFinder()
adapter = EpheAdapter()

RASI_NAMES = [
    RasiName.ARIES, RasiName.TAURUS, RasiName.GEMINI, RasiName.CANCER,
    RasiName.LEO, RasiName.VIRGO, RasiName.LIBRA, RasiName.SCORPIO,
    RasiName.SAGITTARIUS, RasiName.CAPRICORN, RasiName.AQUARIUS, RasiName.PISCES
]

NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

VIMSHOTTARI_LORDS = [
    PlanetName.KETU, PlanetName.VENUS, PlanetName.SUN, PlanetName.MOON,
    PlanetName.MARS, PlanetName.RAHU, PlanetName.JUPITER, PlanetName.SATURN, PlanetName.MERCURY
]

def resolve_timezone(lat: float, lon: float) -> str:
    tz_name = tf.timezone_at(lng=lon, lat=lat)
    if not tz_name:
        raise ValueError("Could not resolve timezone for the given coordinates.")
    return tz_name

def calculate_nakshatra(norm_degree: float) -> NakshatraData:
    norm_degree = norm_degree % 360.0
    
    # 27 nakshatras, each is 13 degrees 20 minutes
    nak_len = 360.0 / 27.0
    nak_idx = int((norm_degree / nak_len) + 1e-9)
    
    # degree in nakshatra
    degree_in_nak = norm_degree - (nak_idx * nak_len)
    
    # ensure it doesn't drop below 0 due to float precision
    if degree_in_nak < 0:
        degree_in_nak = 0.0
        
    # 4 padas per nakshatra
    pada = int((degree_in_nak * 108.0 / 360.0) + 1e-9) + 1
    pada = min(4, pada)
    
    lord = VIMSHOTTARI_LORDS[nak_idx % 9]
    
    return NakshatraData(
        nakshatra_num=nak_idx + 1,
        nakshatra_name=NAKSHATRA_NAMES[nak_idx],
        pada=pada,
        lord=lord,
        degree_in_nakshatra=degree_in_nak
    )

def calculate_chart_position(name: PlanetName, norm_degree: float, speed: float) -> ChartPosition:
    norm_degree = norm_degree % 360.0
    
    # Use math.floor to avoid floating point issues at exact boundaries
    rasi_idx = int(math.floor(norm_degree / 30.0))
    degree_in_rasi = norm_degree - (rasi_idx * 30.0)
    rasi = RASI_NAMES[rasi_idx]
    
    is_retrograde = speed < 0
    
    nak_data = calculate_nakshatra(norm_degree)
    
    # Navamsa: D9. Each sign is divided into 9 parts of 3 deg 20 min.
    # Total 108 navamsas in 360 degrees.
    part_in_rasi = int((degree_in_rasi * 108.0 / 360.0) + 1e-9)
    part_in_rasi = min(8, part_in_rasi)
    
    # Rasi mapping for Navamsa:
    # Aries, Leo, Sagittarius (Fire) start from Aries.
    # Taurus, Virgo, Capricorn (Earth) start from Capricorn.
    # Gemini, Libra, Aquarius (Air) start from Libra.
    # Cancer, Scorpio, Pisces (Water) start from Cancer.
    
    element = rasi_idx % 4
    if element == 0: # Fire
        start_idx = 0 # Aries
    elif element == 1: # Earth
        start_idx = 9 # Capricorn
    elif element == 2: # Air
        start_idx = 6 # Libra
    else: # Water
        start_idx = 3 # Cancer
        
    navamsa_rasi_idx = (start_idx + part_in_rasi) % 12
    
    return ChartPosition(
        name=name,
        norm_degree=norm_degree,
        rasi_num=rasi_idx + 1,
        rasi=RASI_NAMES[navamsa_rasi_idx] if False else RASI_NAMES[rasi_idx], # Wait, navamsa_rasi has its own field
        degree_in_rasi=degree_in_rasi,
        is_retrograde=is_retrograde,
        nakshatra=nak_data,
        navamsa_rasi_num=navamsa_rasi_idx + 1,
        navamsa_rasi=RASI_NAMES[navamsa_rasi_idx]
    )

def generate_chart(birth: BirthData) -> ChartData:
    tz_str = birth.tz_str or resolve_timezone(birth.lat, birth.lon)
    
    # Check if True Node was requested, use Mean Node as default
    use_true_node = getattr(birth, "use_true_node", False)
    adapter.set_node_type(use_true_node)
    
    dt = datetime.datetime(birth.year, birth.month, birth.day, birth.hour, birth.minute, birth.second)
    
    if tz_str.startswith("+") or tz_str.startswith("-"):
        # Fixed offset like +05:30
        sign = 1 if tz_str.startswith("+") else -1
        parts = tz_str[1:].split(":")
        h = int(parts[0])
        m = int(parts[1]) if len(parts) > 1 else 0
        offset_delta = datetime.timedelta(hours=h, minutes=m) * sign
        tz = datetime.timezone(offset_delta)
        dt_aware = dt.replace(tzinfo=tz)
    else:
        tz = ZoneInfo(tz_str)
        dt_aware = dt.replace(tzinfo=tz)
    
    # Calculate offset
    offset = dt_aware.utcoffset()
    if offset is None:
        offset_hours = 0.0
    else:
        offset_hours = offset.total_seconds() / 3600.0
        
    dt_utc = dt_aware.astimezone(datetime.timezone.utc)
    
    hour_ut = dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
    jd_ut = adapter.get_julian_day(dt_utc.year, dt_utc.month, dt_utc.day, hour_ut)
    
    adapter.set_ayanamsa_lahiri()
    ayanamsa = adapter.get_ayanamsa(jd_ut)
    
    # Planets
    planets_data = {}
    for p in [PlanetName.SUN, PlanetName.MOON, PlanetName.MARS, PlanetName.MERCURY, 
              PlanetName.JUPITER, PlanetName.VENUS, PlanetName.SATURN, PlanetName.RAHU, PlanetName.KETU]:
        lon, lat, speed = adapter.get_planet_position(jd_ut, p.value)
        planets_data[p] = calculate_chart_position(p, lon, speed)
        
    # Houses & Ascendant
    cusps, ascmc = adapter.get_houses(jd_ut, birth.lat, birth.lon)
    # ascmc[0] is Ascendant
    asc_lon = ascmc[0]
    
    asc_pos = calculate_chart_position(PlanetName.ASCENDANT, asc_lon, 1.0) # Ascendant is always direct
    
    # Arudha Lagna
    from backend.engine.arudha import get_arudha_lagna
    from backend.engine.roles import get_lord_of_house
    
    lagna_num = asc_pos.rasi_num
    lagna_lord_name = get_lord_of_house(lagna_num, 1)
    
    # We might have Rahu/Ketu as co-lords for Scorpio/Aquarius, but classical AL uses Mars/Saturn.
    # RASI_LORDS correctly assigns Mars to Scorpio and Saturn to Aquarius.
    lagna_lord_pos = planets_data[lagna_lord_name]
    al_num = get_arudha_lagna(lagna_num, lagna_lord_pos.rasi_num)
    
    return ChartData(
        ayanamsa=ayanamsa,
        julian_day_ut=jd_ut,
        tz_str=tz_str,
        tz_offset_hours=offset_hours,
        ascendant=asc_pos,
        planets=planets_data,
        houses=list(cusps),
        arudha_lagna_rasi_num=al_num
    )
