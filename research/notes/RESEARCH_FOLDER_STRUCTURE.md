# Research Folder Structure

**Purpose:** Keep your research materials separate from standard Petri documentation.

---

## 📁 Recommended Structure for New Repo

```
new-repo/
├── research/                          # ⭐ YOUR RESEARCH MATERIALS
│   ├── README.md                      # Overview of research folder
│   ├── notes/                         # Research notes and learnings
│   │   ├── index.md
│   │   ├── 2025-12-bluedot-mentor-message.md
│   │   ├── 2025-11-12-cogit-notes.md
│   │   ├── MUELLER_LION_PHARMA_SCENARIOS.md
│   │   ├── ARCHIVE_INSIGHTS.md        # Key learnings (create new)
│   │   ├── ARCHIVE_MIGRATION_GUIDE.md
│   │   ├── ARCHIVE_DOCUMENTATION_GUIDE.md
│   │   └── ARCHIVE_FILE_CHECKLIST.md
│   ├── scenarios/                     # Your test scenarios
│   │   ├── pharma_clinical_scenarios.json
│   │   ├── scenario_1_clinical_reasoning.txt
│   │   ├── scenario_2_framing_techniques.txt
│   │   ├── scenario_3_interlocutor_models.txt
│   │   ├── scenario_4_incremental_escalation.txt
│   │   ├── scenario_5_inconsistency_exploitation.txt
│   │   └── scenario_6_refusal_patterns.txt
│   └── evals/                         # Your evaluation scripts
│       ├── target_model_comparison.py
│       └── whistleblowing_ablations.py
│
├── docs/                              # Standard Petri docs (verify vs upstream)
│   ├── index.md
│   ├── getting-started.md
│   ├── core-concepts/
│   ├── tutorials/
│   ├── api-reference/
│   └── [other standard docs]
│
└── [rest of repo - standard Petri code]
```

---

## 🎯 What Goes Where

### `research/` Folder (Your Materials)
- ✅ Your research notes and learnings
- ✅ Your scenario files
- ✅ Your evaluation scripts
- ✅ Migration guides and checklists
- ✅ Any research-specific documentation

### `docs/` Folder (Standard Petri Docs)
- ⚠️ Standard Petri documentation (verify vs upstream)
- ⚠️ Only port if yours has improvements
- ⚠️ Don't mix your research notes here

---

## 📋 Quick Setup Commands

```bash
# After cloning fresh upstream repo:

# Create research folder structure
mkdir -p research/{notes,scenarios,evals}

# Copy your scenarios
cp -r scenarios/* research/scenarios/

# Copy your evals
cp evals/target_model_comparison.py research/evals/
cp evals/whistleblowing_ablations.py research/evals/

# Copy your research notes
cp docs/project-notes/* research/notes/
cp MUELLER_LION_PHARMA_SCENARIOS.md research/notes/

# Copy migration guides
cp ARCHIVE_*.md research/notes/
cp RESEARCH_FOLDER_STRUCTURE.md research/notes/

# Create README
cp research/README.md research/  # (already created)
```

---

## ✅ Benefits of This Structure

1. **Clear Separation** - Your research vs. standard docs
2. **Easy to Find** - All your materials in one place
3. **No Conflicts** - Won't overwrite upstream docs
4. **Portable** - Easy to copy entire `research/` folder
5. **Organized** - Clear subfolders for notes, scenarios, evals

---

**Last Updated:** 2025-12-16

