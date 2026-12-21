# QA Issues

## NEEDS HUMAN
- We need golden chart JSON files under `tests/fixtures/golden/*.json` containing JHora outputs (with coordinates, time, and planet longitudes) for cross-checking in `test_verification_gates.py`.


- **Discrepancy Found**: `nak_idx`, `pada`, and `navamsa_rasi_idx` calculation uses floating point division `//` (e.g. `norm_degree // nak_len`) which fails at exact boundaries like `40.0 // (360.0/27.0)` yielding `2` instead of `3`. 
- **Chart Inputs**: Any chart where a planet is exactly at a boundary (e.g., 40.0 degrees, 20.0 degrees in rasi).
- **Expected vs Actual**: Expected nakshatra index 3 at 40.0 degrees; Actual evaluates to 2. Expected navamsa index 6 at 20.0 degrees in rasi; Actual evaluates to 5.
- **Suspected Cause**: Floating point precision issues with `//` operator in Python when dividing by a recurring decimal like `13.3333` or `3.3333`. Should use `math.floor(degree * factor)` or an epsilon.

