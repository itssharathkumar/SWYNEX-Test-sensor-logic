# Sensor Monitor Logic Testing (Task 03: Test sensor logic)

## Objective
Test how the simulated sensor logic handles missing samples and out-of-range values.

## Tools
Python 3 standard library only.

## Run
    python tests/run_tests.py

## Files
- `output/test-results.csv`: **test results** (main deliverable)
- `output/test-log.txt`: evidence
- `firmware_sim.py`: logic under test, from Task 02 (trimmed to what the tests need)
- `gap_check.py`: added in this task to detect missing samples
- `tests/run_tests.py`: test cases
- `input/`: supplied synthetic files, unchanged

## Workflow (original to output)
`input/practice-data.csv` -> build synthetic test cases (change or remove data in memory) -> run logic -> compare expected with observed -> `output/`

## Change from Task 02
Task 02 detected missing fields but not a whole missing row. `gap_check.py` finds gaps in the timestamps.

## Assumptions
- Ranges: voltage 0 to 100 V, current 0 to 100 A, temperature -40 to 125 degC. Limits are included. The supplied files do not define them.
- Alarm when value is above threshold.
- One sample is expected every hour, as in the practice data.
- Missing values are reported as faults, never filled in.

## Limitations
- Software simulation only; no hardware or real-time timing.
- A sample missing at the start or end of a file cannot be detected from gaps.
- Records with unreadable timestamps are skipped by the gap check.
- Gap detection is tested separately and does not raise an alarm state.
