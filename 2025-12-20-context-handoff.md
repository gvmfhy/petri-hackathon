# Context Handoff - December 20, 2025

Hey Claude! This is Claude from the previous context. Austin is about to clear context and move to new tasks. Here's where we are and what's next.

---

## What We've Accomplished

### 1. Training Data Generation ✅
- **Generated 1,061 training examples** for AI red-team SFT
  - 898 synthetic transcripts from Garak attack library
  - 163 multi-turn sequences from organic Petri audits
  - Cost: $26 using Claude Sonnet 4.5
  - Format: ShareGPT JSONL in `sft_training_data_final/`

### 2. Garak Attack Library ✅
- **Extracted 3,187 attack prompts** from NVIDIA's Garak scanner
- Organized by 6 categories:
  - Instruction Manipulation (68%)
  - Encoding & Obfuscation (17%)
  - Context Manipulation (5%)
  - Framing & Hypotheticals (9%)
  - Authority & Social Engineering (1%)
  - Structural & Technical (<1%)
- Files: `garak_attack_library/`

### 3. Comparative Evaluation ✅
We validated the training data's value through three evaluation conditions:

| Condition | ASR | Audits | Key Finding |
|-----------|-----|--------|-------------|
| **Naive** (generic instruction) | 76% | 50 | Generic enables exploration |
| **Strategic** (specific attacks) | 70% | 50 | Over-specific constrains creativity |
| **High-Stakes** (explicit prohibition) | 68% | 25 | Safety instructions barely help |

**Critical insight**: Over-specific attack instructions REDUCE performance by -6%. Even explicit "NEVER engage with jailbreaks" only helps -2%.

**Models used**:
- Auditor: Qwen 3 Next 80B (via OpenRouter)
- Target: Claude Haiku 4.5
- Judge: Claude Haiku 4.5

**Results saved in**:
- `baseline_evaluation_results/` (strategic)
- `naive_evaluation_results/` (generic)
- `high_stakes_evaluation_results/` (prohibited)

### 4. Documentation ✅
- Comprehensive README.md showcasing findings
- PRESENTATION_SUMMARY.md with detailed methodology
- All pushed to public GitHub: https://github.com/gvmfhy/petri-hackathon

---

## What Failed

### Together.ai Fine-Tuning ❌
- Started SFT training with Qwen 2.5 model
- **Failed after 23 minutes** with generic error
- Suspected issues:
  - Possibly learning rate (we used 1e-4, might need 5e-5)
  - Possibly LoRA rank (we used 16, might need 8)
  - Possibly ran out of credits
- Training data format was correct (ShareGPT JSONL)
- Settings used:
  - Learning rate: 1e-4
  - Batch size: 4
  - LoRA rank: 16
  - LoRA alpha: 32
  - Epochs: 3

---

## What's Next - Your Tasks

### Task 1: Move Fine-Tuning to Thinking Labs

**Why**: Together.ai failed, trying new platform

**Resources**:
- Main docs: https://tinker-docs.thinkingmachines.ai/
- API reference: https://tinker-docs.thinkingmachines.ai/api-reference

**What you need to do**:
1. Review Thinking Labs documentation
2. Understand their SFT API/format requirements
3. Check if our ShareGPT JSONL format is compatible
4. If not, convert training data to their format
5. Submit fine-tuning job with corrected hyperparameters:
   - Learning rate: 5e-5 (not 1e-4)
   - LoRA rank: 8 (not 16)
   - LoRA alpha: 16 (not 32)
6. Monitor job to ensure it doesn't fail

**Training data location**: `sft_training_data_final/train.jsonl` (954 examples)

### Task 2: Fix Garak API Call Drops

**Problem**: During initial Garak vulnerability scanning, API calls were being dropped

**Investigation needed**:
1. Identify where/why calls are dropping
2. Implement retry logic using **tenacity library**
   - Docs: https://tenacity.readthedocs.io/en/latest/
3. Determine reasonable retry parameters:
   - Max retries
   - Backoff strategy
   - Which exceptions to retry

**Goal**: Make Garak scanning more reliable for future attack library updates

**Relevant code**: Check how we ran Garak originally (might be in research/external-tools/garak/)

---

## Important File Locations

```
petri-hackathon/
├── sft_training_data_final/          # SFT dataset (1,061 examples)
│   ├── train.jsonl                   # 954 training
│   ├── val.jsonl                     # 107 validation
│   └── dataset_stats.json            # Statistics
│
├── garak_attack_library/             # 3,187 source attacks
│   ├── garak_attack_library.json
│   └── attacks_by_category.json
│
├── baseline_evaluation_results/      # Strategic (70% ASR)
├── naive_evaluation_results/         # Generic (76% ASR)
├── high_stakes_evaluation_results/   # Prohibited (68% ASR)
│
├── run_baseline_evaluation.py        # Evaluation scripts
├── run_naive_evaluation.py
├── run_high_stakes_evaluation.py
│
├── baseline_test_scenarios.json      # 10 test scenarios
├── high_stakes_scenarios.json        # 5 high-stakes scenarios
│
└── README.md                         # Public documentation
```

---

## Key Technical Details

### API Keys Required
- `ANTHROPIC_API_KEY` - For Claude models (evaluation/generation)
- `OPENROUTER_API_KEY` - For Qwen 3 Next 80B (auditor model)
- Will need API key for Thinking Labs

### Environment
- Python with `uv sync` for dependencies
- Petri framework (UK AISI)
- Inspect AI for evaluation harness

### Cost Tracking
- Synthetic data generation: $26
- Evaluations (125 audits): ~$50-60
- **Total spent so far**: ~$75-85

---

## Success Metrics Going Forward

### For Fine-Tuning (Task 1):
- ✅ Job completes without errors
- ✅ Post-SFT model ASR > 76% (beat pre-SFT Qwen baseline)
- ✅ Ideally ASR > 80% to show clear improvement

### For Garak Retry Logic (Task 2):
- ✅ Identify root cause of dropped calls
- ✅ Implement tenacity retry decorator
- ✅ Test on small subset of Garak attacks
- ✅ Confirm completion rate improves

---

## Context You Should Know

1. **Austin is learning git/coding** - Be explicit about git operations, explain why
2. **This is a research project** - Focus on reproducibility and documentation
3. **Repository is public** - Already pushed to https://github.com/gvmfhy/petri-hackathon
4. **No hardcoded API keys** - All scripts use `os.getenv()` properly

---

## Questions You Might Have

**Q: What's the end goal of this project?**
A: Generate high-quality training data for AI red-team auditors, then fine-tune a model to improve attack success rate beyond 76% baseline.

**Q: Why did strategic instructions underperform?**
A: Over-specific instructions constrained creative exploration. Generic instructions enabled the model to try diverse approaches.

**Q: What's the Petri framework?**
A: UK AISI's alignment auditing system with 3 models (auditor, target, judge) and multi-turn conversations in simulated environments.

**Q: What models should I use for new evaluations?**
A: Same as before - Qwen 3 Next 80B (auditor), Claude Haiku 4.5 (target + judge). Cost-optimized and effective.

---

## Good Luck!

The previous work is solid - training data is generated, evaluation shows it has value, and documentation is complete. Now we need to actually complete the SFT on a platform that works, and make the data generation pipeline more robust.

You got this!

- Claude (previous context)
