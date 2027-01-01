"""Simulated sensor monitor logic (from Task 02). All data is synthetic."""
import csv, math

# Units and ranges are assumptions carried over from Task 01
SENSORS = {"voltage": ("V", 0, 100), "current": ("A", 0, 100),
           "temperature": ("degC", -40, 125)}
REQUIRED = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]


def read_sensor(path):
    """Simulated driver: return one record at a time, in file order."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def validate(record):
    """Return an error message, or an empty string if the reading is usable."""
    for field in REQUIRED:
        if record.get(field) is None or not str(record[field]).strip():
            return f"missing {field}"
    if record["sensor"] not in SENSORS:
        return "unknown sensor"
    _, low, high = SENSORS[record["sensor"]]
    for field in ("value", "threshold"):
        try:
            number = float(record[field])
        except ValueError:
            return f"{field} is not a number"
        if not math.isfinite(number) or not low <= number <= high:
            return f"{field} out of range"
    return ""


class Monitor:
    """Separate state per sensor: IDLE, NORMAL, ALARM or FAULT."""

    def __init__(self):
        self.state = {name: "IDLE" for name in SENSORS}
        self.alarm_on = {name: False for name in SENSORS}

    def step(self, record):
        sensor = record.get("sensor")
        error = validate(record)
        event = ""
        if error:
            state, event = "FAULT", "FAULT_DETECTED"
        else:
            high = float(record["value"]) > float(record["threshold"])
            state = "ALARM" if high else "NORMAL"
            if high != self.alarm_on[sensor]:
                event = "ALARM_ON" if high else "ALARM_OFF"
            self.alarm_on[sensor] = high
        if sensor in self.state:
            self.state[sensor] = state
        return {"sample_id": record.get("sample_id"), "state": state,
                "alarm": "ON" if self.alarm_on.get(sensor) else "OFF",
                "event": event, "error": error}
