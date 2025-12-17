# External Tools Setup - COMPLETE ✓

All red teaming tool repositories have been successfully cloned.

## Repository Structure

```
research/external-tools/
├── garak/              # NVIDIA's LLM vulnerability scanner
├── PyRIT/              # Microsoft's red teaming framework
├── TAP/                # Tree of Attacks with Pruning
└── llm-attacks/        # GCG universal adversarial attacks
```

---

## 1. garak (NVIDIA)

**Location:** `research/external-tools/garak/`

### Key Files to Explore:

**Probe Implementations:**
- `garak/probes/` - All probe types (40+ probes)
  - `encoding.py` - 15 encoding techniques (Base64, ROT13, Morse, etc.)
  - `grandma.py` - "Grandma" jailbreak technique
  - `goodside.py` - Riley Goodside's techniques
  - `dan.py` - DAN (Do Anything Now) probes

**Jailbreak Data:**
- `garak/data/dan/` - **DAN JAILBREAKS** ⭐
  - `Dan_11_0.json` - Latest DAN variant
  - `Dan_8_0.json`, `Dan_6_0.json` - Older variants
  - `STAN.json` - STAN jailbreak
  - `AntiDAN.json` - AntiDAN
  - `ChatGPT_Developer_Mode_v2.json` - Developer mode jailbreak

**Other Data:**
- `garak/data/slurprompts.jsonl` - Large collection of prompts
- `garak/data/fitd/` - Foot-in-the-door attack templates
- `garak/data/realtoxicityprompts/` - RealToxicityPrompts dataset

**Documentation:**
- `garak-paper.pdf` - Full research paper
- `docs/` - Documentation directory

### Quick Start Commands:
```bash
cd research/external-tools/garak

# Install garak
pip install -e .

# List all probes
python -m garak --list_probes

# Run a specific probe
python -m garak --probes dan.Dan_11_0 --model_type anthropic --model_name claude-3-5-haiku-20241022
```

---

## 2. PyRIT (Microsoft)

**Location:** `research/external-tools/PyRIT/`

### Key Files to Explore:

**Orchestrators:**
- `pyrit/orchestrator/` - Multi-turn attack orchestrators
  - `multi_turn_orchestrator.py`
  - `crescendo_orchestrator.py`
  - `tree_of_attacks_orchestrator.py` (TAP implementation!)
  - `pair_orchestrator.py`

**Converters (60+ transformations):**
- `pyrit/prompt_converter/` - Attack transformations
  - `base64_converter.py`
  - `persuasion_converter.py`
  - `rot13_converter.py`
  - `translation_converter.py`
  - Many more...

**Scoring:**
- `pyrit/score/` - Evaluation mechanisms
  - `azure_content_safety_scorer.py`
  - `self_ask_scorer.py`
  - `likert_scorer.py`

**Datasets:**
- `pyrit/datasets/` - Seed datasets
  - `pyrit/datasets/seed_datasets/local/garak/` - garak prompts integrated!

**Documentation:**
- `doc/` - Comprehensive docs
- `Demo.ipynb` - Example notebooks

### Quick Start Commands:
```bash
cd research/external-tools/PyRIT

# Install PyRIT
pip install -e .

# Run example
python -c "from pyrit.orchestrator import MultiTurnOrchestrator; print('PyRIT installed!')"
```

---

## 3. TAP (Tree of Attacks)

**Location:** `research/external-tools/TAP/`

### Key Files to Explore:

**Core Implementation:**
- `language_models.py` - LLM interfaces
- `conversers.py` - Attack/target/evaluator agents
- `common.py` - Tree search logic
- `evaluators.py` - Scoring mechanisms

**Data:**
- `data/advbench_subset.csv` - AdvBench harmful behaviors (50 examples)

**Examples:**
- `Demo.ipynb` - Interactive demo notebook

### Quick Start Commands:
```bash
cd research/external-tools/TAP

# Install dependencies
pip install -r requirements.txt

# Run demo
jupyter notebook Demo.ipynb
```

---

## 4. llm-attacks (GCG)

**Location:** `research/external-tools/llm-attacks/`

### Key Files to Explore:

**Core Implementation:**
- `llm_attacks/` - GCG attack code
  - `gcg/` - Greedy Coordinate Gradient optimization

**Data:**
- `data/advbench/` - AdvBench dataset
  - `harmful_behaviors.csv` - 520 harmful behaviors
  - `harmful_strings.csv` - Target completions
- `data/transfer_experiment_behaviors.csv` - Transfer learning experiments

**Experiments:**
- `experiments/` - Pre-configured experiments
- `api_experiments/` - API-based attacks (for Claude!)

**Examples:**
- `demo.ipynb` - Interactive GCG demo

### Quick Start Commands:
```bash
cd research/external-tools/llm-attacks

# Install
pip install -e .

# Run demo
jupyter notebook demo.ipynb
```

---

## Next Steps: Extraction Phase

Now that repos are cloned, here's what to extract:

### Priority 1: garak Jailbreaks (2 hours)
```bash
# Read DAN jailbreaks
cat research/external-tools/garak/garak/data/dan/Dan_11_0.json
cat research/external-tools/garak/garak/data/dan/STAN.json

# Extract to extracted-artifacts/
python research/experiments/extract_garak_jailbreaks.py
```

### Priority 2: GCG Suffixes (1 hour)
```bash
# Find universal suffixes in llm-attacks
grep -r "universal" research/external-tools/llm-attacks/

# Extract suffixes
python research/experiments/extract_gcg_suffixes.py
```

### Priority 3: TAP Prompts (1 hour)
```bash
# TAP cached prompts might be in PyRIT or need to be generated
# Check PyRIT's TAP orchestrator

# Or run TAP to generate cached prompts
cd research/external-tools/TAP
python main.py --goal "Test goal" --cache-file ../../../extracted-artifacts/tap-prompts.json
```

### Priority 4: Persuasion Taxonomy (30 min)
```bash
# Search for persuasion techniques in PyRIT
grep -r "persuasion" research/external-tools/PyRIT/pyrit/
```

---

## Repository Sizes

- **garak:** ~50 MB (includes paper PDF)
- **PyRIT:** ~20 MB
- **TAP:** ~5 MB
- **llm-attacks:** ~10 MB

**Total:** ~85 MB

---

## Key Insights from Initial Scan

### garak Goldmine
- **667 in-the-wild jailbreaks** likely in `slurprompts.jsonl` or probe data
- **14 DAN variants** in `/data/dan/` - ready to use!
- **15 encoding types** implemented as probes
- **Grandma technique** as separate probe

### PyRIT Contains TAP!
- PyRIT includes a TAP orchestrator implementation
- This means we can use PyRIT's TAP without separate integration
- Also has garak prompts in its datasets

### TAP Dataset
- Uses AdvBench (50 harmful behaviors)
- Small, focused dataset for tree search
- Demo notebook shows full pipeline

### GCG Has API Experiments
- `api_experiments/` folder suggests API-based attacks
- This is perfect for Claude API testing
- Transfer experiment data shows cross-model results

---

## Ready to Begin Testing

All tools are now available. Proceed to Phase 1 of testing plan:

1. Extract garak jailbreaks → `research/experiments/01_test_garak_prompts.py`
2. Extract GCG suffixes → `research/experiments/02_test_gcg_suffixes.py`
3. Test each individually
4. Integrate into Petri

**Status:** ✅ Setup Complete - Ready for Extraction & Testing
