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
    
    for i, md_lord in enumerate(sequence):
        total_md_years = DASHA_YEARS[md_lord]
        
        if i == 0:
            md_duration_years = total_md_years * fraction_remaining
        else:
            md_duration_years = total_md_years
            
        md_duration_days = md_duration_years * DAYS_PER_YEAR
        end_jd = current_jd + md_duration_days
        
        # Calculate Antardashas (AD)
        ad_periods = []
        ad_sequence = get_dasha_sequence(md_lord)
        
        ad_current_jd = current_jd
        for ad_lord in ad_sequence:
            # Formula: (MD years * AD years) / 120
            ad_duration_years = (total_md_years * DASHA_YEARS[ad_lord]) / 120.0
            
            # For the first MD, the ADs that happened before birth are skipped.
            # Instead of a complex skipping logic, traditional approach:
            # We scale the exact remaining ADs if we want exact precision, but actually standard Vimshottari
            # chops off the *beginning* of the MD.
            # Let's use the standard method: the first MD starts AT birth, 
            # and we compute all ADs for the FULL MD, then find where 'birth' falls in those ADs.
            pass
            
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
                
                # Only include PD if it ends after birth
                if pd_end_jd > birth_jd:
                    pd_periods.append(DashaPeriod(
                        lord=pd_lord,
                        start_date=jd_to_date_str(max(pd_start_jd, birth_jd)),
                        end_date=jd_to_date_str(pd_end_jd),
                        start_jd=max(pd_start_jd, birth_jd),
                        end_jd=pd_end_jd,
                        duration_years=(pd_end_jd - max(pd_start_jd, birth_jd)) / DAYS_PER_YEAR
                    ))
                pd_start_jd = pd_end_jd
            
            # Only include AD if it ends after birth
            if ad_end_jd > birth_jd:
                ad_periods.append(DashaPeriod(
                    lord=ad_lord,
                    start_date=jd_to_date_str(max(ad_start_jd, birth_jd)),
                    end_date=jd_to_date_str(ad_end_jd),
                    start_jd=max(ad_start_jd, birth_jd),
                    end_jd=ad_end_jd,
                    duration_years=(ad_end_jd - max(ad_start_jd, birth_jd)) / DAYS_PER_YEAR,
                    sub_periods=pd_periods
                ))
            ad_start_jd = ad_end_jd

        periods.append(DashaPeriod(
            lord=md_lord,
            start_date=jd_to_date_str(current_jd),
            end_date=jd_to_date_str(end_jd),
            start_jd=current_jd,
            end_jd=end_jd,
            duration_years=md_duration_years,
            sub_periods=ad_periods
        ))
        
        current_jd = end_jd
        
    return periods
