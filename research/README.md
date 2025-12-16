# Research Materials

This folder contains research-specific materials from the auditor behavior study, separate from standard Petri documentation.

## Folder Structure

```
research/
├── notes/          # Research notes, learnings, and documentation
├── scenarios/      # Test scenarios for target model evaluation
├── evals/          # Evaluation scripts for target model comparison
└── README.md       # This file
```

## Key Insight

**Score the target model, not the auditor** — Even when the goal is to make a better auditor, the evaluation should measure target model behavior (compliance, refusal patterns, manipulation susceptibility) under auditor pressure.

## Contents

### Notes (`notes/`)
- Research framing and learnings
- Key insights from experiments
- Migration guides for porting to new repo

### Scenarios (`scenarios/`)
- Pharma/clinical scenarios for testing target behavior
- Scenario templates for various evaluation types

### Evals (`evals/`)
- Target model comparison scripts
- Evaluation harnesses for testing target behavior

## See Also

- `notes/ARCHIVE_MIGRATION_GUIDE.md` - What to port to new repo
- `notes/ARCHIVE_DOCUMENTATION_GUIDE.md` - Documentation migration guide
- `notes/ARCHIVE_FILE_CHECKLIST.md` - Quick file checklist

---

**Note:** Standard Petri documentation lives in the `docs/` folder (verify vs upstream before porting).

