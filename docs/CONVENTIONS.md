# Conventions

This document details the calculation conventions and edge cases.

## Chara Karakas Tie Handling
If two planets have exactly the same degree in a sign, Python's stable sort is used, which preserves their natural order (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn). In classical astrology, a tie might lead to both planets becoming the same Karaka and the next Karaka being skipped, but for algorithmic consistency, this engine assigns distinct roles.

## Vimshottari Dasha
A year length of 365.2425 days (Gregorian calendar average) is used for all Vimshottari calculations.

## Mismatches
Any mismatch >0.05° compared to PyJHora must be explained here.
