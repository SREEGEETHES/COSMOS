from backend.engine.models import PlanetName
import datetime
from typing import List, Optional
from pydantic import BaseModel

DASHA_YEARS = {
    PlanetName.KETU: 7.0,
    PlanetName.VENUS: 20.0,
    PlanetName.SUN: 6.0,
    PlanetName.MOON: 10.0,
    PlanetName.MARS: 7.0,
    PlanetName.RAHU: 18.0,
    PlanetName.JUPITER: 16.0,
    PlanetName.SATURN: 19.0,
    PlanetName.MERCURY: 17.0
}

DASHA_ORDER = [
    PlanetName.KETU, PlanetName.VENUS, PlanetName.SUN, PlanetName.MOON,
    PlanetName.MARS, PlanetName.RAHU, PlanetName.JUPITER, PlanetName.SATURN, PlanetName.MERCURY
]

class DashaPeriod(BaseModel):
    lord: PlanetName
    start_date: str # ISO format or readable date
    end_date: str
    start_jd: float
    end_jd: float
    duration_years: float
    sub_periods: Optional[List['DashaPeriod']] = None

def get_dasha_sequence(start_lord: PlanetName) -> List[PlanetName]:
    idx = DASHA_ORDER.index(start_lord)
    return DASHA_ORDER[idx:] + DASHA_ORDER[:idx]

def jd_to_date_str(jd: float) -> str:
    # 1 Julian year = 365.2425 days (Gregorian)
    # Simple conversion using swisseph is possible but let's approximate or use datetime for readable format
    import swisseph as swe
    y, m, d, h = swe.revjul(jd)
    dt = datetime.datetime(y, m, d) + datetime.timedelta(hours=h)
    return dt.strftime("%Y-%m-%d")

def calculate_vimshottari(moon_nakshatra_lord: PlanetName, moon_degree_in_nak: float, birth_jd: float) -> List[DashaPeriod]:
    """
    moon_degree_in_nak: 0 to 13.333333 (13 degrees 20 minutes)
    """
    total_nak_len = 360.0 / 27.0
    fraction_passed = moon_degree_in_nak / total_nak_len
    fraction_remaining = 1.0 - fraction_passed
    
    sequence = get_dasha_sequence(moon_nakshatra_lord)
    
    periods = []
    current_jd = birth_jd
    
    DAYS_PER_YEAR = 365.2425 # Standard convention
    
    MAX_END_JD = birth_jd + 120.0 * DAYS_PER_YEAR

    for i in range(10):
        md_lord = sequence[i % 9]
        total_md_years = DASHA_YEARS[md_lord]
        
        if i == 0:
            md_duration_years = total_md_years * fraction_remaining
        elif i == 9:
            md_duration_years = total_md_years * fraction_passed
        else:
            md_duration_years = total_md_years
            
        # If the 10th period has practically 0 duration, skip it
        if md_duration_years < 1e-5:
            continue
            
        md_duration_days = md_duration_years * DAYS_PER_YEAR
        end_jd = current_jd + md_duration_days
        
        # Calculate Antardashas (AD)
        ad_periods = []
        ad_sequence = get_dasha_sequence(md_lord)
        
        # Simplified standard approach for ADs of the FIRST MD:
        # We calculate the full MD starting from (birth - passed_years).
        full_md_start_jd = birth_jd - (total_md_years * fraction_passed * DAYS_PER_YEAR)
        if i == 0:
            ad_start_jd = full_md_start_jd
        else:
            ad_start_jd = current_jd
            
        ad_periods = []
        for ad_lord in ad_sequence:
            ad_total_years = (total_md_years * DASHA_YEARS[ad_lord]) / 120.0
            ad_total_days = ad_total_years * DAYS_PER_YEAR
            ad_end_jd = ad_start_jd + ad_total_days
            
            # Compute PDs (Pratyantardashas) for this AD
            pd_periods = []
            pd_sequence = get_dasha_sequence(ad_lord)
            pd_start_jd = ad_start_jd
            for pd_lord in pd_sequence:
                pd_total_years = (ad_total_years * DASHA_YEARS[pd_lord]) / 120.0
                pd_total_days = pd_total_years * DAYS_PER_YEAR
                pd_end_jd = pd_start_jd + pd_total_days
                
                real_pd_start = max(pd_start_jd, birth_jd)
                real_pd_end = min(pd_end_jd, MAX_END_JD)
                
                if real_pd_end > real_pd_start:
                    pd_periods.append(DashaPeriod(
                        lord=pd_lord,
                        start_date=jd_to_date_str(real_pd_start),
                        end_date=jd_to_date_str(real_pd_end),
                        start_jd=real_pd_start,
                        end_jd=real_pd_end,
                        duration_years=(real_pd_end - real_pd_start) / DAYS_PER_YEAR
                    ))
                pd_start_jd = pd_end_jd
            
            real_ad_start = max(ad_start_jd, birth_jd)
            real_ad_end = min(ad_end_jd, MAX_END_JD)
            
            if real_ad_end > real_ad_start:
                ad_periods.append(DashaPeriod(
                    lord=ad_lord,
                    start_date=jd_to_date_str(real_ad_start),
                    end_date=jd_to_date_str(real_ad_end),
                    start_jd=real_ad_start,
                    end_jd=real_ad_end,
                    duration_years=(real_ad_end - real_ad_start) / DAYS_PER_YEAR,
                    sub_periods=pd_periods
                ))
            ad_start_jd = ad_end_jd

        real_md_start = max(current_jd, birth_jd)
        real_md_end = min(end_jd, MAX_END_JD)
        
        if real_md_end > real_md_start:
            periods.append(DashaPeriod(
                lord=md_lord,
                start_date=jd_to_date_str(real_md_start),
                end_date=jd_to_date_str(real_md_end),
                start_jd=real_md_start,
                end_jd=real_md_end,
                duration_years=(real_md_end - real_md_start) / DAYS_PER_YEAR,
                sub_periods=ad_periods
            ))
        
        current_jd = end_jd
        
    return periods
