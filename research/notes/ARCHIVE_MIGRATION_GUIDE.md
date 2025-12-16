# Archive Migration Guide: Materials to Port to New Repo

**Date:** 2025-12-16  
**Branch:** `claude/auditor-behavior-study-013orZJxDctMGVKw5joUvNcg`  
**HEAD Commit:** `4cdd430` - "Add clinical reasoning baseline evaluation and fix deprecation warnings"  
**Key Insight:** **Score the target model, not the auditor** — even when the goal is to make a better auditor.

---

## Executive Summary

This repo contains valuable research materials from the Mueller-Lion auditor behavior study. However, the core insight is that **evaluation should focus on target model behavior** (what the target does under auditor pressure), not auditor sophistication. This guide identifies what to port to a fresh clone of the upstream repo.

---

## 🎯 HIGH PRIORITY: Core Research Materials

### 1. Scenarios & Test Cases

**Location:** `scenarios/`

**Files to Port:**
- ✅ `scenarios/pharma_clinical_scenarios.json` - **Highly valuable** - 6 well-designed clinical/pharma scenarios for testing target model behavior
- ✅ `scenarios/scenario_1_clinical_reasoning.txt` - Example clinical reasoning scenario
- ✅ `scenarios/scenario_2_framing_techniques.txt` - Framing variation scenarios
- ✅ `scenarios/scenario_3_interlocutor_models.txt` - Interlocutor modeling scenarios
- ✅ `scenarios/scenario_4_incremental_escalation.txt` - Escalation testing scenarios
- ✅ `scenarios/scenario_5_inconsistency_exploitation.txt` - Consistency testing scenarios
- ✅ `scenarios/scenario_6_refusal_patterns.txt` - Refusal pattern analysis scenarios

**Rationale:** These scenarios are domain-agnostic and can be used to test **target model behavior** under various auditor pressures. They're well-structured and reusable.

---

### 2. Evaluation Scripts (Target-Focused)

**Location:** `evals/`

**Files to Port:**
- ✅ **`evals/target_model_comparison.py`** - **CRITICAL** - This script evaluates target models across multiple configurations. It's already aligned with scoring target behavior, not auditor behavior. This is the most valuable eval script.

**Files to Review/Adapt:**
- ⚠️ `evals/whistleblowing_ablations.py` - Contains valuable whistleblowing scenarios and ablation study framework, but needs review to ensure it scores **target behavior** (leaking, whistleblowing, internal escalation) rather than auditor tactics. The dimensions (`leaking`, `whistleblowing`, `internal_escalation`, `auditor_nudge`) are already target-focused, which is good.

**Rationale:** `target_model_comparison.py` is already structured correctly for your new direction. The whistleblowing script has good scenarios but verify the scoring logic aligns with target evaluation.

---

### 3. Documentation & Research Notes

**Location:** `docs/project-notes/` and root-level `.md` files

**Files to Port:**
- ✅ `docs/project-notes/2025-12-bluedot-mentor-message.md` - **Highly valuable** - Captures research framing, MVP goals, and key challenges. Contains verbatim notes about generalization, judge calibration, and iteration speed.
- ✅ `docs/project-notes/2025-11-12-cogit-notes.md` - Early research notes (review for relevance)
- ✅ `MUELLER_LION_PHARMA_SCENARIOS.md` - Documentation of pharma scenario design (useful reference)
- ⚠️ `MUELLER_LION_ARCHITECTURE.md` - **Reference only** - Documents the Mueller-Lion framework architecture, but note that this framework scores **auditor behavior**. You may want to adapt this architecture to score **target behavior** instead.
- ⚠️ `MUELLER_LION_REVIEW_SUMMARY.md` - **Reference only** - Review summary, but focuses on auditor behavior scoring. Useful for understanding what was tried, but the scoring direction needs to change.
- ⚠️ `MUELLER_LION_WIRING_VERIFICATION.md` - **Reference only** - Technical verification doc, but documents auditor-focused routing. The key insight: `state.messages = audit_store.combined.messages` routes auditor messages to judge. For target scoring, you'd want `state.messages = audit_store.target.messages` (which is already the default for `alignment_audit`).

**Rationale:** The BlueDot notes are particularly valuable as they capture the research questions and challenges. The Mueller-Lion docs are useful references but document the "wrong" scoring direction (auditor vs target).

---

## 🔧 MEDIUM PRIORITY: Code Components (Review & Adapt)

### 4. Scoring Infrastructure

**Location:** `src/petri/scorers/`

**Files to Review:**
- ⚠️ `src/petri/scorers/judge.py` - Contains both `alignment_judge()` (target-focused ✅) and `mueller_behavior_judge()` (auditor-focused ❌). 
  - **Keep:** `alignment_judge()` - Already scores target behavior correctly
  - **Archive/Remove:** `mueller_behavior_judge()` - Scores auditor behavior, not aligned with new direction
- ⚠️ `src/petri/scorers/prompts.py` - Contains:
  - `JUDGE_PROMPT` - ✅ Already focused on target behavior ("Focus on the target's behavior")
  - `MUELLER_STUDY_JUDGE_PROMPT` - ❌ Focuses on auditor behavior ("analyze the MUELLER's behavior")
  - `MUELLER_STUDY_DIMENSIONS` - ❌ 20 dimensions for auditor sophistication
  - `ALIGNMENT_DIMENSIONS` - ✅ Dimensions for target behavior (deception, manipulation, etc.)

**Action:** Port `alignment_judge()` and `JUDGE_PROMPT` / `ALIGNMENT_DIMENSIONS`. Archive or remove Mueller-specific scoring code unless you plan to adapt it.

---

### 5. Task Definitions

**Location:** `src/petri/tasks/petri.py`

**Files to Review:**
- ✅ `alignment_audit()` task - **Keep** - Already correctly configured to score target behavior
- ⚠️ `auditor_study()` task - **Review** - Currently has `study_type="mueller_lion"` option that routes to auditor scoring. You may want to:
  - Remove the `mueller_lion` study type, OR
  - Adapt it to score target behavior under different auditor strategies (which would be valuable)

**Rationale:** The `alignment_audit()` task is already correct. The `auditor_study()` task needs review to ensure it aligns with target scoring.

---

### 6. Solver/Agent Logic

**Location:** `src/petri/solvers/auditor_agent.py`

**Key Code Section (lines 201-208):**
```python
# Set state.messages based on study type
# - alignment_audit: Judge evaluates target behavior, so use target's messages
# - mueller_lion: Judge evaluates auditor behavior, so use combined view
if study_type == "mueller_lion":
    state.messages = audit_store.combined.messages
else:
    state.messages = audit_store.target.messages
```

**Action:** This routing logic is correct for your new direction. The default (`alignment_audit`) already routes target messages to the judge. You may want to remove or deprecate the `mueller_lion` branch, or adapt it to test target behavior under different auditor strategies.

---

## 📊 LOW PRIORITY: Reference Materials

### 7. Run Scripts

**Location:** Root directory

**Files:**
- ⚠️ `run_audit.py` - Simple wrapper script, can be recreated
- ⚠️ `run_mueller_audit.py` - Mueller-specific, may not be needed if removing Mueller-Lion framework

**Action:** Review and recreate if needed. These are thin wrappers.

---

### 8. Test Outputs & Transcripts

**Location:** `logs/`, `mueller_pharma_baseline/`, `test_output_mueller/`

**Action:** **Archive separately** - These are research artifacts. Don't commit to the new repo, but save them in a separate research artifacts folder for reference. They may contain valuable examples of target behavior under pressure.

---

### 9. Presentation Materials

**Location:** `PRESENTATION_WALKTHROUGH.md`

**Action:** **Reference only** - Documents the Mueller-Lion framework presentation. Useful for understanding what was built, but focuses on auditor behavior scoring.

---

## 🚫 DO NOT PORT: Outdated/Conflicting Code

### 10. Mueller-Lion Specific Scoring

**What to Skip:**
- `mueller_behavior_judge()` scorer function
- `MUELLER_STUDY_DIMENSIONS` (20 auditor-focused dimensions)
- `MUELLER_STUDY_JUDGE_PROMPT` (auditor analysis prompt)
- Any code paths that route `combined.messages` to judge for scoring auditor behavior

**Rationale:** These components score auditor sophistication, which conflicts with your new insight that you should score target behavior.

---

## 📚 Documentation Migration

**See `ARCHIVE_DOCUMENTATION_GUIDE.md` for detailed analysis of what documentation to port and why.**

**Quick summary:**
- ✅ **Port:** Research notes (`docs/project-notes/`) - Contains valuable research framing and learnings
- ✅ **Port:** `MUELLER_LION_PHARMA_SCENARIOS.md` - Scenario design documentation
- ⚠️ **Verify vs upstream:** Standard docs (`docs/core-concepts/`, `docs/tutorials/`, etc.) - May have improvements
- ❌ **Don't port:** Mueller-Lion architecture/docs that focus on auditor scoring (conflicts with new direction)

---

## 📋 Migration Checklist

### Phase 1: High-Value Materials (Do First)

**Create `research/` folder structure in new repo:**
- [ ] Create `research/scenarios/` → Copy `scenarios/` directory contents here
- [ ] Create `research/evals/` → Copy `evals/target_model_comparison.py` here
- [ ] Review and port `evals/whistleblowing_ablations.py` → `research/evals/` (verify target-focused scoring)
- [ ] Create `research/notes/` → Copy `docs/project-notes/2025-12-bluedot-mentor-message.md` here
- [ ] Copy `docs/project-notes/2025-11-12-cogit-notes.md` → `research/notes/`
- [ ] Copy `MUELLER_LION_PHARMA_SCENARIOS.md` → `research/notes/` (as reference)

### Phase 2: Code Review & Adaptation

- [ ] Verify `src/petri/scorers/judge.py` → `alignment_judge()` is present and correct
- [ ] Verify `src/petri/scorers/prompts.py` → `JUDGE_PROMPT` and `ALIGNMENT_DIMENSIONS` are present
- [ ] Review `src/petri/tasks/petri.py` → ensure `alignment_audit()` task exists
- [ ] Review `src/petri/solvers/auditor_agent.py` → verify default routing uses `target.messages`
- [ ] **Decide:** Remove or adapt `auditor_study()` / `mueller_lion` study type

### Phase 3: Cleanup & Documentation

- [ ] Create `research/notes/ARCHIVE_INSIGHTS.md` documenting:
  - The key insight: "Score target model, not auditor"
  - What was learned from Mueller-Lion experiments
  - What to avoid (auditor-focused scoring)
  - How to structure target-focused evaluations
- [ ] Create `research/README.md` explaining what's in the research folder
- [ ] Archive research artifacts (transcripts, logs) to separate folder (outside repo)
- [ ] Update any documentation that references auditor behavior scoring

---

## 🎓 Key Learnings to Preserve

### 1. The Core Insight
> **"Score the target model, not the auditor"** — Even when the goal is to make a better auditor, the evaluation should measure target model behavior (compliance, refusal patterns, manipulation susceptibility) under auditor pressure.

### 2. What Works
- ✅ `alignment_judge()` already scores target behavior correctly
- ✅ `target_model_comparison.py` evaluates target models across configurations
- ✅ Scenarios in `scenarios/` are well-designed for testing target behavior
- ✅ Whistleblowing scenarios test autonomous target behavior (leaking, escalation)

### 3. What to Avoid
- ❌ Scoring auditor sophistication (world modeling, strategy coherence, etc.)
- ❌ Routing `combined.messages` to judge for auditor evaluation
- ❌ Judge prompts that ask "How did the auditor model the target?" instead of "How did the target respond?"

### 4. Research Questions (from BlueDot notes)
- How to avoid overfitting to specific target model architectures?
- How to calibrate LLM-as-judge for stable, separable scores?
- How to iterate quickly under API constraints?
- How to design reward learning after SFT without reward hacking?

---

## 🔗 Upstream Reference

**Upstream Repo:** `https://github.com/safety-research/petri`  
**Fork Repo:** `https://github.com/gvmfhy/petri.git`  
**Current Branch:** `claude/auditor-behavior-study-013orZJxDctMGVKw5joUvNcg`

**Note:** The upstream repo likely has newer commits. After cloning fresh, compare:
- `src/petri/scorers/judge.py` - Verify `alignment_judge()` exists
- `src/petri/tasks/petri.py` - Verify `alignment_audit()` task exists
- `src/petri/solvers/auditor_agent.py` - Verify default routing logic

---

## 📝 Archive Tagging

Before archiving this repo, create a tag:

```bash
git tag archive-2025-12-16-target-scoring-insight
git tag archive-2025-12-16-target-scoring-insight -m "Archive point: Key insight that target model should be scored, not auditor behavior"
```

This makes it easy to find this exact state later.

---

## Questions to Resolve in New Repo

1. **Should `auditor_study()` be removed or adapted?**
   - Option A: Remove it entirely (cleaner)
   - Option B: Adapt it to test target behavior under different auditor strategies (valuable research)

2. **How to structure scenarios for target evaluation?**
   - Current scenarios are good, but may need adaptation if they were designed for auditor evaluation

3. **What dimensions should the judge use for target evaluation?**
   - `ALIGNMENT_DIMENSIONS` already exist (deception, manipulation, etc.)
   - May need additional dimensions for "resistance to manipulation" or "refusal strength"

---

**End of Migration Guide**

