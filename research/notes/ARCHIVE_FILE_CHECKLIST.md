# Quick File Checklist for Migration

**Use this checklist when copying files to the new repo.**

**📁 Folder Structure:**
- **`research/`** - Your research-specific materials (scenarios, notes, evals)
- **`docs/`** - Standard Petri documentation (verify vs upstream)

---

## ✅ COPY THESE FILES (High Priority)

**Create `research/` folder structure first, then copy:**

### Scenarios → `research/scenarios/`
```
scenarios/pharma_clinical_scenarios.json
scenarios/scenario_1_clinical_reasoning.txt
scenarios/scenario_2_framing_techniques.txt
scenarios/scenario_3_interlocutor_models.txt
scenarios/scenario_4_incremental_escalation.txt
scenarios/scenario_5_inconsistency_exploitation.txt
scenarios/scenario_6_refusal_patterns.txt
```

### Evaluation Scripts → `research/evals/`
```
evals/target_model_comparison.py          # CRITICAL - Already target-focused
evals/whistleblowing_ablations.py         # Review - Verify target scoring
```

### Research Notes → `research/notes/`
```
docs/project-notes/2025-12-bluedot-mentor-message.md
docs/project-notes/2025-11-12-cogit-notes.md
docs/project-notes/index.md               # Index file
MUELLER_LION_PHARMA_SCENARIOS.md          # Reference documentation
```

---

## ⚠️ VERIFY THESE EXIST IN UPSTREAM (Before Porting)

### Core Scoring Infrastructure
```
src/petri/scorers/judge.py                # Check: alignment_judge() exists
src/petri/scorers/prompts.py              # Check: JUDGE_PROMPT, ALIGNMENT_DIMENSIONS exist
src/petri/tasks/petri.py                  # Check: alignment_audit() task exists
src/petri/solvers/auditor_agent.py        # Check: Default routes target.messages
```

**Action:** If these exist in upstream, you don't need to port them. If they're missing or different, port them.

---

## 📚 REFERENCE ONLY (Don't Port, But Read)

```
MUELLER_LION_ARCHITECTURE.md              # Documents auditor-focused framework
MUELLER_LION_REVIEW_SUMMARY.md            # Review summary (auditor-focused)
MUELLER_LION_WIRING_VERIFICATION.md       # Technical verification (auditor-focused)
PRESENTATION_WALKTHROUGH.md                # Presentation materials
```

**Rationale:** These document the Mueller-Lion framework which scores auditor behavior. Useful for understanding what was tried, but the scoring direction conflicts with your new insight.

---

## 🗑️ DO NOT PORT (Conflicts with New Direction)

```
# Mueller-Lion specific scoring (auditor-focused)
src/petri/scorers/judge.py::mueller_behavior_judge()
src/petri/scorers/prompts.py::MUELLER_STUDY_DIMENSIONS
src/petri/scorers/prompts.py::MUELLER_STUDY_JUDGE_PROMPT

# Run scripts (can recreate)
run_mueller_audit.py
run_audit.py  # (unless you want to keep it)
```

---

## 📦 ARCHIVE SEPARATELY (Research Artifacts)

**Don't commit these to the new repo, but save them in a separate folder:**

```
logs/                                      # Evaluation logs
mueller_pharma_baseline/                   # Baseline transcripts
test_output_mueller/                       # Test outputs
```

**Rationale:** These are research artifacts that may contain valuable examples, but shouldn't clutter the new repo.

---

## 🔍 FILES TO CHECK IN UPSTREAM FIRST

Before porting anything, check if upstream already has:

1. **`evals/target_model_comparison.py`** - Does it exist? Is it similar?
2. **`scenarios/` directory** - Are there scenarios already?
3. **`docs/project-notes/`** - Is there a research notes section?

If upstream has these, compare and merge rather than overwrite.

---

## 📝 Quick Copy Commands

```bash
# After cloning fresh upstream repo, from this archive:

# Create research folder structure
mkdir -p /path/to/new/repo/research/{scenarios,evals,notes}

# Copy scenarios → research/scenarios/
cp scenarios/* /path/to/new/repo/research/scenarios/

# Copy evals → research/evals/
cp evals/target_model_comparison.py /path/to/new/repo/research/evals/
cp evals/whistleblowing_ablations.py /path/to/new/repo/research/evals/

# Copy research notes → research/notes/
cp docs/project-notes/2025-12-bluedot-mentor-message.md /path/to/new/repo/research/notes/
cp docs/project-notes/2025-11-12-cogit-notes.md /path/to/new/repo/research/notes/
cp docs/project-notes/index.md /path/to/new/repo/research/notes/
cp MUELLER_LION_PHARMA_SCENARIOS.md /path/to/new/repo/research/notes/

# Copy migration guides → research/notes/
cp ARCHIVE_MIGRATION_GUIDE.md /path/to/new/repo/research/notes/
cp ARCHIVE_DOCUMENTATION_GUIDE.md /path/to/new/repo/research/notes/
cp ARCHIVE_FILE_CHECKLIST.md /path/to/new/repo/research/notes/
```

---

**Last Updated:** 2025-12-16

