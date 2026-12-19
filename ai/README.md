# AI-Forward Employee Listening Analytics

This directory contains the AI-forward extension of the Employee Listening & Organizational Health Analytics portfolio project.

## Objectives

- Generate a separate synthetic employee-comment dataset.
- Analyze employee comments for themes and sentiment.
- Validate automated theme predictions against simulated ground-truth labels.
- Produce evidence-backed organizational insights with privacy safeguards.

## Data and privacy

All employee and comment data used in this project are synthetic. Existing survey datasets are treated as read-only inputs and must not be overwritten.
Group-level reporting must suppress groups with fewer than 10 usable responses. Results should not be used to identify individual employees or make individual-level employment decisions.

## Reproducibility

Scripts should use documented random seeds and write new outputs only to this directory unless a future step explicitly specifies otherwise. Linked employee-level synthetic comments are written to the Git-ignored `ai/outputs/private/` directory.

## Phase 3 qualitative analysis

See the [implementation report](../docs/phase3.md) for the local runner, model comparison, privacy checks and aggregate schemas. Use the [Phase 3 dependencies](phase3/requirements.txt) with Python 3.12. Keep all linked data under the ignored private directory.
