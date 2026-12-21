# Conventions

This document details the calculation conventions and edge cases.

## Astronomical Calculations
- **Ayanamsa:** Lahiri (Chitra Paksha) via PySwissEph (`swe.SIDM_LAHIRI`).
- **Zodiac:** Sidereal.
- **Rahu/Ketu:** By default, **Mean Node** is used for Rahu, perfectly matching standard JHora references (which yield e.g. 12°19' vs True Node's 11°58' in our tests). A configuration parameter (`use_true_node=True`) is provided as an alternative. Ketu is exactly 180 degrees from Rahu.
- **Aspects:** Full Graha Drishti aspects based on whole-sign counting. Orbs are also calculated.

## Chara Karakas Tie Handling
If two planets have exactly the same degree in a sign, Python's stable sort is used, which preserves their natural order (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn). In classical astrology, a tie might lead to both planets becoming the same Karaka and the next Karaka being skipped, but for algorithmic consistency, this engine assigns distinct roles.

## Vimshottari Dasha
A year length of 365.2425 days (Gregorian calendar average) is used for all Vimshottari calculations.

## Mismatches
Any mismatch >0.05° compared to PyJHora must be explained here.
A small discrepancy of up to 0.02° (1.2 arcmin) is tolerated for the Moon and other fast-moving bodies when comparing with JHora outputs due to minor differences in planetary algorithms, nutation/aberration models, and precise ayanamsa implementations between JHora and Swiss Ephemeris.
