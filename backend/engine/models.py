from pydantic import BaseModel
from typing import Optional, List, Dict
from enum import Enum
import datetime

class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class PlanetName(str, Enum):
    SUN = "Sun"
    MOON = "Moon"
    MARS = "Mars"
    MERCURY = "Mercury"
    JUPITER = "Jupiter"
    VENUS = "Venus"
    SATURN = "Saturn"
    RAHU = "Rahu"
    KETU = "Ketu"
    ASCENDANT = "Lagna"

class RasiName(str, Enum):
    ARIES = "Aries"
    TAURUS = "Taurus"
    GEMINI = "Gemini"
    CANCER = "Cancer"
    LEO = "Leo"
    VIRGO = "Virgo"
    LIBRA = "Libra"
    SCORPIO = "Scorpio"
    SAGITTARIUS = "Sagittarius"
    CAPRICORN = "Capricorn"
    AQUARIUS = "Aquarius"
    PISCES = "Pisces"

class BirthData(BaseModel):
    name: str = "Anonymous"
    gender: Gender = Gender.MALE
    year: int
    month: int
    day: int
    hour: int
    minute: int
    second: int = 0
    place: str = ""
    lat: float
    lon: float
    tz_str: Optional[str] = None # Will be resolved if not provided
    use_true_node: bool = False # Use Mean Node by default

class Position(BaseModel):
    lon: float
    lat: float = 0.0
    speed: float = 0.0

class PlanetPosition(BaseModel):
    name: PlanetName
    norm_degree: float # 0-360
    is_retrograde: bool
    speed: float

class NakshatraData(BaseModel):
    nakshatra_num: int # 1 to 27
    nakshatra_name: str
    pada: int # 1 to 4
    lord: PlanetName
    degree_in_nakshatra: float

class ChartPosition(BaseModel):
    name: PlanetName
    norm_degree: float
    rasi_num: int # 1 to 12
    rasi: RasiName
    degree_in_rasi: float # 0 to 30
    is_retrograde: bool
    nakshatra: NakshatraData
    navamsa_rasi_num: int
    navamsa_rasi: RasiName

class ChartData(BaseModel):
    ayanamsa: float
    julian_day_ut: float
    tz_str: str
    tz_offset_hours: float
    ascendant: ChartPosition
    planets: Dict[PlanetName, ChartPosition]
    houses: List[float] # Bhava madhya (equal house cusps for reference)
    arudha_lagna_rasi_num: Optional[int] = None
    gulika_rasi_num: Optional[int] = None
    mandi_rasi_num: Optional[int] = None
