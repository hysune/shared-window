"""Check the local dates and times in a proposed invitation against shared windows."""
import argparse
import csv
from pathlib import Path
from overlap import load, earliest, utc


def check(windows, invitation, minutes):
    target = earliest(windows, minutes)
    if target is None:
        raise ValueError("No shared slot for this duration")
    rows = csv.DictReader(invitation, strict=True)
    if rows.fieldnames != ["person", "start", "end"]:
        raise ValueError("Expected person,start,end")
    seen = set()
    for row in rows:
        if None in row or None in row.values():
            raise ValueError("Check the invitation columns")
        name, start, end = (row[k].strip() for k in rows.fieldnames)
        if name not in windows or name in seen:
            raise ValueError("Unexpected or repeated participant")
        if (utc(start), utc(end)) != target:
            raise ValueError(f"{name}: the invitation differs from the proposed UTC slot")
        seen.add(name)
    if seen != set(windows):
        raise ValueError("Missing participant in invitation")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("windows", type=Path)
    parser.add_argument("invitation", type=Path)
    parser.add_argument("--minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        with args.windows.open(encoding="utf-8-sig", newline="") as f:
            windows = load(f)
        with args.invitation.open(encoding="utf-8-sig", newline="") as f:
            start, end = check(windows, f, args.minutes)
    except (OSError, ValueError, OverflowError, csv.Error) as exc:
        parser.exit(1, f"Check failed: {exc}\n")
    print("All invitation rows match the earliest shared slot.")
    print(f"UTC: {start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M}")


if __name__ == "__main__":
    main()
