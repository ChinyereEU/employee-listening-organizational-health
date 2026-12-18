#!/usr/bin/env python3
"""Validate generated synthetic employee comments stored in private output."""

import csv
import sys
from pathlib import Path

PATH = Path("ai/outputs/private/synthetic_employee_comments.csv")


def main() -> int:
    if not PATH.exists():
        print(f"ERROR: Output file not found: {PATH}", file=sys.stderr)
        return 1

    with PATH.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        fieldnames = reader.fieldnames or []

    required_fields = {
        "synthetic_comment_id",
        "employee_id",
        "survey_wave",
        "synthetic_comment",
        "ground_truth_theme",
        "ground_truth_tone",
        "source_scale",
        "source_scale_score",
        "is_synthetic",
    }
    missing = required_fields - set(fieldnames)
    if missing:
        print(f"ERROR: Missing required columns: {sorted(missing)}", file=sys.stderr)
        return 1

    checks = {
        "Output exists": PATH.exists(),
        "Has rows": len(rows) > 0,
        "All marked synthetic": all(r["is_synthetic"] == "TRUE" for r in rows),
        "All comments nonempty": all(r["synthetic_comment"].strip() for r in rows),
        "Distinct comment IDs": len({r["synthetic_comment_id"] for r in rows}) == len(rows),
        "Distinct employee-wave pairs": len({
            (r["employee_id"], r["survey_wave"]) for r in rows
        }) == len(rows),
    }

    print("Output path:", PATH)
    print("Rows:", len(rows))
    print("Columns:", fieldnames)
    for label, passed in checks.items():
        print(f"  [{'PASS' if passed else 'FAIL'}] {label}")

    print("\nFirst 3 synthetic examples (ground-truth theme/tone only):")
    for row in rows[:3]:
        print(f"- [{row['ground_truth_theme']}; {row['ground_truth_tone']}] {row['synthetic_comment']}")

    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
