"""Task 03 tests: missing samples and out-of-range values. Test inputs are synthetic."""
import csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from firmware_sim import Monitor, read_sensor
from gap_check import find_missing

DATA = list(read_sensor(ROOT / "input" / "practice-data.csv"))
BASE = {"sample_id": "SYN-TEST", "timestamp": "2026-01-01T08:00:00Z",
        "sensor": "voltage", "value": "42", "threshold": "60", "status": "open"}


def one(**change):
    out = Monitor().step({**BASE, **change})
    return f"{out['state']} {out['error'] or '-'}"


def gaps(records):
    found = find_missing(records)
    return f"{len(found)} missing {' '.join(found)}".strip()


def after_fault():
    monitor = Monitor()
    for value in ("75", "150"):
        out = monitor.step({**BASE, "value": value})
    return f"{out['state']} alarm={out['alarm']}"


def recovery():
    monitor = Monitor()
    for value in ("", "42"):
        out = monitor.step({**BASE, "value": value})
    return f"{out['state']} alarm={out['alarm']}"


def baseline():
    monitor = Monitor()
    states = [monitor.step(r)["state"] for r in DATA]
    return f"records={len(states)} alarm={states.count('ALARM')} fault={states.count('FAULT')} gaps={len(find_missing(DATA))}"


OK, OUT = "NORMAL -", "FAULT value out of range"
cases = [
    ("T01", "Normal input", "NORMAL -", one),
    ("T02", "Missing or empty input (value)", "FAULT missing value", lambda: one(value="")),
    ("T03", "Constraint violation (voltage 150)", OUT, lambda: one(value="150")),
    ("T04", "Missing threshold", "FAULT missing threshold", lambda: one(threshold="")),
    ("T05", "Missing sensor name", "FAULT missing sensor", lambda: one(sensor="")),
    ("T06", "Missing timestamp", "FAULT missing timestamp", lambda: one(timestamp="")),
    ("T07", "Voltage below range (-1)", OUT, lambda: one(value="-1")),
    ("T08", "Voltage above range (101)", OUT, lambda: one(value="101")),
    ("T09", "Voltage lower limit (0) accepted", OK, lambda: one(value="0")),
    ("T10", "Voltage upper limit (100) accepted", "ALARM -", lambda: one(value="100")),
    ("T11", "Current above range (101)", OUT, lambda: one(sensor="current", value="101")),
    ("T12", "Temperature below range (-41)", OUT, lambda: one(sensor="temperature", value="-41")),
    ("T13", "Temperature above range (126)", OUT, lambda: one(sensor="temperature", value="126")),
    ("T14", "Threshold out of range (150)", "FAULT threshold out of range", lambda: one(threshold="150")),
    ("T15", "Non-numeric value", "FAULT value is not a number", lambda: one(value="abc")),
    ("T16", "NaN value", OUT, lambda: one(value="nan")),
    ("T17", "One sample removed (SAMPLE-0005)", "1 missing 2026-01-01T12:00:00Z", lambda: gaps(DATA[:4] + DATA[5:])),
    ("T18", "Two samples in a row removed", "2 missing 2026-01-01T12:00:00Z 2026-01-01T13:00:00Z", lambda: gaps(DATA[:4] + DATA[6:])),
    ("T19", "No samples at all", "0 missing", lambda: gaps([])),
    ("T20", "Out-of-range reading keeps active alarm", "FAULT alarm=ON", after_fault),
    ("T21", "Good reading after fault recovers", "NORMAL alarm=OFF", recovery),
    ("T22", "Full practice data baseline", "records=24 alarm=13 fault=0 gaps=0", baseline),
]

rows = []
for test_id, name, expected, run in cases:
    observed = run()
    rows.append([test_id, name, expected, observed, "PASS" if observed == expected else "FAIL", "output/test-log.txt"])

(ROOT / "output").mkdir(exist_ok=True)
with open(ROOT / "output" / "test-results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    writer.writerows(rows)
passed = sum(r[4] == "PASS" for r in rows)
text = "".join(f"{r[0]} {r[4]} {r[1]}\n  expected: {r[2]}\n  observed: {r[3]}\n" for r in rows)
text += f"Passed {passed} of {len(rows)}\n"
(ROOT / "output" / "test-log.txt").write_text(text)
print(text)
