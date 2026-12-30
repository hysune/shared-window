"""Find the first shared slot from explicitly provided time windows."""
import argparse
import csv
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path


def utc(text):
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d[+-](?:[01]\d|2[0-3]):[0-5]\d", text):
        raise ValueError("Include the date, minute and offset, e.g. 2026-06-18T09:15+09:00")
    return datetime.fromisoformat(text).astimezone(timezone.utc)


def merge(intervals):
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((start, end))
    return result


def load(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != ["person", "start", "end"]:
        raise ValueError("Expected person,start,end")
    by_person = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("Check the CSV columns")
        name, start, end = (row[k].strip() for k in reader.fieldnames)
        a, b = utc(start), utc(end)
        if not name or b <= a:
            raise ValueError("Each row needs an alias and a positive time window")
        by_person.setdefault(name, []).append((a, b))
    if len(by_person) < 2:
        raise ValueError("Include at least two different aliases")
    return {name: merge(spans) for name, spans in by_person.items()}


def earliest(windows, minutes):
    if type(minutes) is not int or minutes < 1:
        raise ValueError("Use a positive whole number of minutes")
    duration = timedelta(minutes=minutes)
    groups = iter(windows.values())
    shared = next(groups)
    for spans in groups:
        shared = [(max(a, c), min(b, d)) for a, b in shared for c, d in spans
                  if max(a, c) < min(b, d)]
    for a, b in sorted(shared):
        if b - a >= duration:
            return a, a + duration
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        with args.csv_path.open(encoding="utf-8-sig", newline="") as f:
            windows = load(f)
        slot = earliest(windows, args.minutes)
    except (OSError, ValueError, OverflowError, csv.Error) as exc:
        parser.error(str(exc))
    print("Participants:", ", ".join(sorted(windows)))
    if slot:
        print("UTC:", " to ".join(t.strftime("%Y-%m-%d %H:%M") for t in slot))
    else:
        print("No shared slot for this duration")
