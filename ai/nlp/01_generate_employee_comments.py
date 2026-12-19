#!/usr/bin/env python3
"""Generate synthetic employee comments for the AI-forward portfolio extension.

Reads existing survey responses as a read-only input and writes a separate
synthetic comment dataset under ai/outputs/.
"""

import csv
import random
import sys
from collections import Counter
from pathlib import Path

SEED = 20261021
INPUT_PATH = Path("data/processed/survey_responses.csv")
OUTPUT_PATH = Path("ai/outputs/private/synthetic_employee_comments.csv")

SCALES = {
    "engagement": "engagement",
    "manager_effectiveness": "manager_support",
    "psychological_safety": "psychological_safety",
    "growth_development": "career_growth",
    "workload_sustainability": "workload",
    "belonging": "belonging",
}

# These are synthetic templates, not quotations from real employees.
COMMENT_TEMPLATES = {
    "engagement": {
        "positive": [
            "I find my work meaningful and enjoy contributing to team goals.",
            "My responsibilities give me opportunities to do work I care about.",
            "I feel motivated when I can see how my work contributes to results.",
        ],
        "mixed": [
            "Some projects are engaging, but priorities can make it hard to stay motivated.",
            "I enjoy parts of my role and would appreciate clearer connections to organizational goals.",
            "My work can be rewarding, although competing demands sometimes reduce my energy.",
        ],
        "improvement": [
            "Clearer priorities would help me focus on the work that matters most.",
            "I would value more opportunities to contribute ideas and solve meaningful problems.",
            "Better coordination across projects would make it easier to do my best work.",
        ],
    },
    "manager_support": {
        "positive": [
            "My manager communicates expectations clearly and makes time to help.",
            "I receive useful feedback and feel supported when challenges come up.",
            "My manager helps the team understand priorities and work through problems.",
        ],
        "mixed": [
            "Manager communication is helpful at times, but feedback could be more consistent.",
            "I can get support when needed, although expectations sometimes change without much notice.",
            "Team support is generally available, but follow-up on concerns could improve.",
        ],
        "improvement": [
            "More consistent feedback would help me understand how to improve.",
            "Clearer expectations during organizational changes would help the team.",
            "I would appreciate more regular conversations about priorities and development.",
        ],
    },
    "psychological_safety": {
        "positive": [
            "I feel comfortable raising concerns and asking questions on my team.",
            "People can discuss mistakes openly and focus on learning from them.",
            "Different viewpoints are welcomed during team discussions.",
        ],
        "mixed": [
            "I can share ideas in some settings, but difficult concerns are harder to raise.",
            "The team discusses problems, although not everyone seems equally comfortable speaking up.",
            "Questions are usually welcomed, but responses to disagreement can vary.",
        ],
        "improvement": [
            "I would like clearer ways to raise concerns and receive follow-up.",
            "Leaders could make it easier to discuss mistakes without assigning blame.",
            "More open discussion of differing viewpoints would help the team learn.",
        ],
    },
    "career_growth": {
        "positive": [
            "I have opportunities to learn skills that support my career goals.",
            "Development conversations help me see possible next steps in my career.",
            "I can access projects that help me build new capabilities.",
        ],
        "mixed": [
            "I have learned in my role, but advancement pathways are not always clear.",
            "Some development opportunities are available, although access can depend on the team.",
            "I want to grow professionally, but day-to-day demands can limit learning time.",
        ],
        "improvement": [
            "Clearer career pathways would help me plan my professional development.",
            "I would appreciate more access to training and stretch assignments.",
            "More transparent promotion criteria would help employees understand how to advance.",
        ],
    },
    "workload": {
        "positive": [
            "My workload is generally manageable, and I can focus on quality work.",
            "The team plans work well enough for me to balance competing priorities.",
            "I usually have the time and resources needed to meet expectations.",
        ],
        "mixed": [
            "Workload is manageable in some periods, but busy cycles can be difficult.",
            "I can meet deadlines, although shifting priorities sometimes create pressure.",
            "The team works well together, but staffing constraints can stretch capacity.",
        ],
        "improvement": [
            "More realistic deadlines would help make workloads sustainable.",
            "Clearer prioritization would help when several urgent requests arrive together.",
            "Additional capacity or better planning would reduce recurring workload pressure.",
        ],
    },
    "belonging": {
        "positive": [
            "I feel respected and included by the people I work with.",
            "My team values different perspectives and helps people feel welcome.",
            "I feel connected to my colleagues and comfortable being myself at work.",
        ],
        "mixed": [
            "I feel included by some colleagues, although cross-team connections could improve.",
            "People are generally respectful, but not everyone has the same opportunities to participate.",
            "I feel connected to my immediate team, but less connected to the wider organization.",
        ],
        "improvement": [
            "More inclusive team discussions would help everyone contribute.",
            "I would welcome more opportunities to build connections across departments.",
            "More consistent recognition of different perspectives would strengthen belonging.",
        ],
    },
}

REQUIRED_COLUMNS = {
    "employee_id",
    "survey_wave",
    "usable_response",
    *SCALES.keys(),
}


def main():
    rng = random.Random(SEED)

    if not INPUT_PATH.exists():
        sys.exit(f"ERROR: Input file not found: {INPUT_PATH}")

    with INPUT_PATH.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        columns = set(reader.fieldnames or [])

    missing = REQUIRED_COLUMNS - columns
    if missing:
        sys.exit(f"ERROR: Required input columns are missing: {sorted(missing)}")

    usable_rows = [
        row for row in rows
        if row["usable_response"].strip().upper() == "TRUE"
    ]

    if not usable_rows:
        sys.exit("ERROR: No usable survey-response records were found.")

    # Preserve the original input and confirm each employee-wave pair is unique.
    pairs = [(row["employee_id"], row["survey_wave"]) for row in usable_rows]
    if len(pairs) != len(set(pairs)):
        sys.exit("ERROR: Duplicate employee-wave pairs found in usable responses.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "synthetic_comment_id",
        "employee_id",
        "survey_wave",
        "survey_date",
        "synthetic_comment",
        "ground_truth_theme",
        "ground_truth_tone",
        "source_scale",
        "source_scale_score",
        "is_synthetic",
    ]

    generated = []
    for index, row in enumerate(usable_rows, start=1):
        # Choose the available experience scale with the lowest score.
        # This creates a known relationship for testing, not a real-world claim.
        scored = []
        for scale in SCALES:
            try:
                score = float(row[scale])
            except (TypeError, ValueError):
                continue
            scored.append((scale, score))

        if not scored:
            sys.exit(
                f"ERROR: No numeric experience-scale scores for "
                f"employee-wave record {row['employee_id']} / {row['survey_wave']}."
            )

        lowest_score = min(score for _, score in scored)
        lowest_scales = [scale for scale, score in scored if score == lowest_score]
        source_scale = rng.choice(lowest_scales)

        # Tone is simulated from the score to make the dataset testable.
        if lowest_score >= 4.0:
            tone = "positive"
        elif lowest_score >= 3.0:
            tone = "mixed"
        else:
            tone = "improvement"

        theme = SCALES[source_scale]
        comment = rng.choice(COMMENT_TEMPLATES[theme][tone])

        generated.append({
            "synthetic_comment_id": f"SYN-CMT-{index:05d}",
            "employee_id": row["employee_id"],
            "survey_wave": row["survey_wave"],
            "survey_date": row.get("survey_date", ""),
            "synthetic_comment": comment,
            "ground_truth_theme": theme,
            "ground_truth_tone": tone,
            "source_scale": source_scale,
            "source_scale_score": f"{lowest_score:.2f}",
            "is_synthetic": "TRUE",
        })

    # Write to a new output path, never to the original survey file.
    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(generated)

    print("Synthetic comment generation complete.")
    print(f"Input records: {len(rows)}")
    print(f"Usable response records: {len(usable_rows)}")
    print(f"Synthetic comments generated: {len(generated)}")
    print(f"Unique employee-wave pairs: {len(set(pairs))}")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Random seed: {SEED}")
    print("All generated comments are synthetic, not actual employee quotations.")

    print("\nGround-truth theme counts:")
    for theme, count in sorted(Counter(r["ground_truth_theme"] for r in generated).items()):
        print(f"  {theme}: {count}")

    print("\nGround-truth tone counts:")
    for tone, count in sorted(Counter(r["ground_truth_tone"] for r in generated).items()):
        print(f"  {tone}: {count}")


if __name__ == "__main__":
    main()
