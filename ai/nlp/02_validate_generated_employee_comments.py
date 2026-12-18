import csv
from pathlib import Path

path = Path("ai/outputs/synthetic_employee_comments.csv")

with path.open(newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    rows = list(reader)

print("Output exists:", path.exists())
print("Rows:", len(rows))
print("Columns:", reader.fieldnames)
print("All marked synthetic:", all(r["is_synthetic"] == "TRUE" for r in rows))
print("All comments nonempty:", all(r["synthetic_comment"].strip() for r in rows))
print("Distinct comment IDs:", len({r["synthetic_comment_id"] for r in rows}))
print("Distinct employee-wave pairs:", len({
    (r["employee_id"], r["survey_wave"]) for r in rows
}))
print("\nFirst 3 synthetic examples:")
for row in rows[:3]:
    print(f"- [{row['ground_truth_theme']}; {row['ground_truth_tone']}] {row['synthetic_comment']}")