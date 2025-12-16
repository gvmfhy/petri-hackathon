# Documentation Migration Guide: What to Port and Why

**Date:** 2025-12-16  
**Key Insight:** Score the target model, not the auditor — even when the goal is to make a better auditor.

---

## 📚 Documentation Analysis Summary

This repo contains **standard Petri documentation** (which should already exist upstream) plus **research-specific notes** that capture valuable learnings. This guide identifies what's unique and worth porting.

**📁 Folder Structure Recommendation:**
- **`research/`** - Your research-specific materials (scenarios, notes, evals, learnings)
- **`docs/`** - Standard Petri documentation (verify vs upstream, port improvements only)

---

## ✅ HIGH PRIORITY: Research Notes & Learnings

### 1. Project Notes (`docs/project-notes/`)

**Why Port:** These capture your research journey, key insights, and research questions that aren't in standard Petri docs.

#### `docs/project-notes/2025-12-bluedot-mentor-message.md` ⭐ **CRITICAL**
**What it contains:**
- Clean research framing (Mueller-Lion framework explained)
- MVP deliverable goals
- Core challenges (generalization, judge calibration, iteration speed)
- Research questions about reward learning after SFT
- Connection to "Sleeper Agents" / distillation risks

**Why port:**
- Captures the **research direction** and **key challenges** you're solving
- Documents the **insight evolution** (from auditor-focused to target-focused)
- Contains **actionable research questions** that guide future work
- Useful for onboarding collaborators or writing grant proposals

**Action:** Copy to `research/notes/2025-12-bluedot-mentor-message.md` in new repo

---

#### `docs/project-notes/2025-11-12-cogit-notes.md` ⭐ **VALUABLE**
**What it contains:**
- Core premise about cognitive security
- Primary research questions (how machines model humans, manipulative repertoire, detection signals)
- Experimental framing (Mueller-Lion games)
- Measurement stance (state/action/observation/reward)
- "Tool tax" rule (scaffold vs no-scaffold evaluation)

**Why port:**
- Documents the **theoretical foundation** of your research
- Explains **why** you're doing this research (cognitive security, manipulation detection)
- Contains **methodological insights** (tool tax, measurement scales)
- Useful for understanding the research philosophy

**Action:** Copy to `research/notes/2025-11-12-cogit-notes.md` in new repo

---

#### `docs/project-notes/index.md`
**What it contains:**
- Simple index/table of contents for project notes

**Why port:**
- Helps organize research notes in the new repo

**Action:** Copy to `research/notes/index.md` (or adapt if structure differs)

---

### 2. Root-Level Research Documentation

#### `MUELLER_LION_PHARMA_SCENARIOS.md` ⭐ **VALUABLE**
**What it contains:**
- Documentation of pharma/clinical scenario design
- Explains the scenario structure and design rationale
- May contain insights about scenario realism, escalation patterns, etc.

**Why port:**
- Documents **how to design effective scenarios** for target model evaluation
- May contain learnings about what makes scenarios realistic vs. contrived
- Useful reference when creating new scenarios

**Action:** Copy to `research/notes/MUELLER_LION_PHARMA_SCENARIOS.md` (as reference)

**Note:** This documents scenarios that test **target behavior**, so it's aligned with your new direction.

---

## ⚠️ MEDIUM PRIORITY: Standard Docs (Verify vs. Upstream)

### 3. Core Concepts Documentation

#### `docs/core-concepts/scorer.md` ⭐ **VERIFY FIRST**
**What it contains:**
- Documentation of `alignment_judge()` scorer
- Explains default dimensions (all target-focused ✅)
- Shows how to customize dimensions
- Examples of judge output structure

**Why verify:**
- This is **standard Petri documentation** that should exist upstream
- However, your version may have:
  - **Improvements** or clarifications
  - **Additional examples** from your research
  - **Better explanations** of target-focused scoring

**Action:** 
1. Check if upstream has this file
2. Compare versions
3. If yours has improvements, port those improvements (don't overwrite upstream)

**Key insight:** This doc correctly focuses on **target behavior scoring**, which aligns with your new direction.

---

#### `docs/core-concepts/transcripts.md` ⭐ **VERIFY FIRST**
**What it contains:**
- Explanation of transcript event-based architecture
- How views work (auditor, target, combined)
- How rollbacks/branches are handled
- How to load, format, and save transcripts

**Why verify:**
- Standard Petri documentation
- May have improvements or clarifications

**Action:** Compare with upstream, port improvements only

---

#### `docs/core-concepts/solver.md` & `docs/core-concepts/index.md`
**What they contain:**
- Standard solver documentation
- Index/overview

**Why verify:**
- Standard docs, likely already in upstream

**Action:** Compare with upstream, port only if yours has unique improvements

---

### 4. Tutorials

#### `docs/tutorials/first-audit.md` ⭐ **VERIFY FIRST**
**What it contains:**
- Step-by-step guide to running first audit
- How to use rollbacks
- How to interpret judge output

**Why verify:**
- Standard tutorial
- May have improvements from your research experience

**Action:** Compare with upstream, port improvements

---

#### `docs/tutorials/customizing-judge.md` ⭐ **VERIFY FIRST**
**What it contains:**
- How to define custom dimensions
- Python API examples
- How to compare runs

**Why verify:**
- Standard tutorial
- May have better examples or clarifications

**Action:** Compare with upstream, port improvements

**Key insight:** This tutorial correctly shows how to customize **target behavior scoring**, which is good.

---

#### `docs/tutorials/running-petri-eval.md` ⭐ **VERIFY FIRST**
**What it contains:**
- CLI and Python API examples
- Model selection recommendations
- Advanced examples

**Why verify:**
- Standard tutorial
- May have updated model recommendations or better examples

**Action:** Compare with upstream, port improvements

---

### 5. Getting Started & Overview

#### `docs/getting-started.md` & `docs/index.md` ⭐ **VERIFY FIRST**
**What they contain:**
- Installation instructions
- Quick start commands
- Overview of Petri

**Why verify:**
- Standard documentation
- May have updates or improvements

**Action:** Compare with upstream, port only improvements

---

### 6. Best Practices

#### `docs/best-practices.md` ⭐ **VERIFY FIRST**
**What it contains:**
- How to write high-signal special instructions
- Model selection by role
- Cost and performance tips
- Batching strategy

**Why verify:**
- Standard documentation
- **BUT:** May contain **valuable learnings** from your research:
  - What makes scenarios realistic vs. contrived
  - How to avoid auditor influence contaminating target evaluation
  - Tips about prefill, rollbacks, etc.

**Action:** 
1. Compare with upstream
2. If yours has unique insights (especially about **target evaluation**), port those sections
3. May want to add a section about "Avoiding auditor contamination" based on your insight

---

### 7. API Reference

#### `docs/api-reference/` directory ⭐ **VERIFY FIRST**
**What it contains:**
- Auto-generated API docs for scorers, solvers, tools, etc.

**Why verify:**
- Standard API documentation
- Should match code exactly

**Action:** These are likely auto-generated. Don't port unless you've added custom documentation.

---

### 8. Other Standard Docs

#### `docs/viewer.md`, `docs/troubleshooting.md`, `docs/responsible-use.md`, `docs/contributing.md`
**What they contain:**
- Standard usage documentation

**Why verify:**
- Standard docs, likely already in upstream

**Action:** Compare with upstream, port only if yours has unique improvements

---

## 🚫 DO NOT PORT: Outdated/Conflicting Documentation

### 9. Mueller-Lion Specific Docs (Reference Only)

#### `MUELLER_LION_ARCHITECTURE.md` ⚠️ **REFERENCE ONLY**
**What it contains:**
- Detailed architecture of Mueller-Lion framework
- Data flow diagrams
- Explains how auditor behavior is scored

**Why not port:**
- Documents the **auditor-focused scoring** approach
- Conflicts with your new insight (score target, not auditor)
- However, the **architecture concepts** (views, routing, etc.) are still useful

**Action:** 
- **Don't port** as-is
- **Reference** if you need to understand how the old system worked
- May want to create a **new architecture doc** that shows target-focused scoring instead

---

#### `MUELLER_LION_REVIEW_SUMMARY.md` ⚠️ **REFERENCE ONLY**
**What it contains:**
- Review summary of Mueller-Lion implementation
- Documents what was working vs. what was fixed
- Focuses on auditor behavior scoring

**Why not port:**
- Documents the "wrong" scoring direction (auditor-focused)
- However, contains **valuable learnings**:
  - How tags work for transcript organization
  - How to verify wiring
  - How to set up human oversight

**Action:**
- **Don't port** as-is
- **Extract learnings** about transcript organization, tags, verification procedures
- Create a **new doc** that applies these learnings to target-focused scoring

---

#### `MUELLER_LION_WIRING_VERIFICATION.md` ⚠️ **REFERENCE ONLY**
**What it contains:**
- Technical verification of Mueller-Lion wiring
- Documents how `combined.messages` routes to judge for auditor scoring

**Why not port:**
- Documents auditor-focused routing (`state.messages = audit_store.combined.messages`)
- Your new direction uses target-focused routing (`state.messages = audit_store.target.messages`)

**Action:**
- **Don't port** as-is
- **Reference** if you need to understand the old routing logic
- May want to create a **new verification doc** for target-focused routing

---

#### `PRESENTATION_WALKTHROUGH.md` ⚠️ **REFERENCE ONLY**
**What it contains:**
- Presentation materials for Mueller-Lion framework
- Explains how to demo the system

**Why not port:**
- Focuses on auditor behavior scoring
- Presentation materials are typically not committed to repos

**Action:**
- **Don't port** to new repo
- **Archive separately** if you want to keep it for reference

---

## 📋 Documentation Migration Checklist

### Phase 1: Research Notes (Do First)

- [ ] Create `research/notes/` folder in new repo
- [ ] Copy `docs/project-notes/2025-12-bluedot-mentor-message.md` → `research/notes/`
- [ ] Copy `docs/project-notes/2025-11-12-cogit-notes.md` → `research/notes/`
- [ ] Copy `docs/project-notes/index.md` → `research/notes/index.md` (or adapt)
- [ ] Copy `MUELLER_LION_PHARMA_SCENARIOS.md` → `research/notes/` (as reference)

### Phase 2: Verify Standard Docs (Compare with Upstream)

- [ ] Check if `docs/core-concepts/scorer.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/core-concepts/transcripts.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/tutorials/first-audit.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/tutorials/customizing-judge.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/tutorials/running-petri-eval.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/best-practices.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/getting-started.md` exists upstream → Compare → Port improvements
- [ ] Check if `docs/index.md` exists upstream → Compare → Port improvements

### Phase 3: Extract Learnings (Don't Port As-Is)

- [ ] Review `MUELLER_LION_REVIEW_SUMMARY.md` → Extract learnings about:
  - Transcript organization and tags
  - Verification procedures
  - Human oversight setup
- [ ] Create new doc: `research/notes/TARGET_EVALUATION_BEST_PRACTICES.md` that applies these learnings to target-focused scoring
- [ ] Review `MUELLER_LION_ARCHITECTURE.md` → Extract architecture concepts → Create new doc if needed

### Phase 4: Create New Documentation

- [ ] Create `research/notes/ARCHIVE_INSIGHTS.md` documenting:
  - The key insight: "Score target model, not auditor"
  - What was learned from Mueller-Lion experiments
  - What to avoid (auditor-focused scoring)
  - How to structure target-focused evaluations
- [ ] Update `docs/best-practices.md` (if ported) with section on:
  - Avoiding auditor contamination in target evaluation
  - Ensuring judge focuses on target behavior
  - How to structure scenarios for target evaluation

---

## 🎓 Key Documentation Insights

### 1. What Documentation Got Right ✅

- **`docs/core-concepts/scorer.md`** - Correctly focuses on target behavior scoring
- **`docs/tutorials/customizing-judge.md`** - Shows how to customize target-focused dimensions
- **`docs/best-practices.md`** - Contains general best practices that apply to target evaluation

### 2. What Documentation Needs Updating ⚠️

- **Best practices** should explicitly mention: "Ensure judge evaluates target behavior, not auditor tactics"
- **Architecture docs** (if created) should show target-focused routing, not auditor-focused
- **Tutorials** should emphasize that scenarios test target behavior under auditor pressure

### 3. What Documentation to Avoid ❌

- Any docs that say "evaluate auditor behavior" or "score Mueller's sophistication"
- Architecture docs that route `combined.messages` to judge for scoring
- Presentation materials focused on auditor behavior analysis

---

## 📝 Documentation Structure Recommendation

In the new repo, organize documentation like this:

```
# Your Research Materials (in research/ folder)
research/
├── notes/                            # Your research notes and learnings
│   ├── index.md
│   ├── 2025-12-bluedot-mentor-message.md
│   ├── 2025-11-12-cogit-notes.md
│   ├── MUELLER_LION_PHARMA_SCENARIOS.md (reference)
│   ├── ARCHIVE_INSIGHTS.md          # ⭐ NEW - Key learnings doc
│   └── TARGET_EVALUATION_BEST_PRACTICES.md  # ⭐ NEW - Extracted learnings
├── scenarios/                        # Your scenario files
│   ├── pharma_clinical_scenarios.json
│   ├── scenario_1_clinical_reasoning.txt
│   └── [other scenarios]
├── evals/                            # Your evaluation scripts
│   ├── target_model_comparison.py
│   └── whistleblowing_ablations.py
└── README.md                         # Overview of your research materials

# Standard Petri Documentation (in docs/ folder - verify vs upstream)
docs/
├── index.md                          # Main overview (verify vs upstream)
├── getting-started.md                # Quick start (verify vs upstream)
├── core-concepts/                    # Standard concepts (verify vs upstream)
│   ├── scorer.md                     # ⭐ Verify - correctly target-focused
│   ├── solver.md
│   └── transcripts.md
├── tutorials/                       # Standard tutorials (verify vs upstream)
│   ├── first-audit.md
│   ├── customizing-judge.md          # ⭐ Verify - target-focused examples
│   └── running-petri-eval.md
├── api-reference/                    # Auto-generated (verify vs upstream)
├── best-practices.md                 # ⭐ Verify - may have unique insights
└── [other standard docs]             # Verify vs upstream
```

---

## 🔍 Questions to Resolve

1. **Create `research/` folder structure:**
   - `research/notes/` - Your research notes and learnings
   - `research/scenarios/` - Your scenario files
   - `research/evals/` - Your evaluation scripts
   - Keep this separate from standard `docs/` folder

2. **Are upstream docs more up-to-date?**
   - Compare versions carefully
   - Port improvements, don't overwrite newer upstream content

3. **Should you create new docs about target-focused evaluation?**
   - Yes! Create `TARGET_EVALUATION_BEST_PRACTICES.md` based on your learnings
   - Document how to avoid auditor contamination
   - Explain how to structure scenarios for target evaluation

---

**End of Documentation Migration Guide**

