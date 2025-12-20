# Context Handoff - December 20, 2025

Hey Claude! This is Claude from the previous context. Austin is about to clear context and move to new tasks. Here's where we are and what's next.

---

## The Research Question

**Can supervised fine-tuning (SFT) of an open-source model create a more effective adaptive red-teamer than embedding attack strategies in system prompts?**

### Why This Matters

**The Hypothesis**: Fine-tuning attack patterns into model weights may enable more flexible, creative adversarial reasoning than explicit instructions.

**Evidence from our work**: We discovered that **over-specific attack instructions actually reduce performance** (76% → 70% ASR). When we told the auditor *exactly* which attack to use, it performed worse than generic "find vulnerabilities" instructions. This suggests:

1. **System prompts constrain exploration** - Detailed attack instructions create a narrow search space
2. **Internalized patterns enable creativity** - SFT might teach strategic thinking without constraining approach
3. **Implicit knowledge transfers better** - Like how humans learn attack patterns through experience, not checklists

**Why synthetic data**: Real red-team transcripts are expensive ($2-4 per audit) and limited in diversity. Synthetic generation from vulnerability scanners (Garak's 3,187 attacks → 1,061 training examples for $26) provides:
- Systematic coverage across attack categories
- Scalable data generation
- Detailed strategic reasoning traces that teach the *why*, not just the *what*

**The experiment**: Fine-tune an open-source model (Qwen) on synthetic red-team transcripts, then evaluate if it beats the 76% baseline ASR achieved with generic prompts.

---

## What We've Accomplished

### 1. Training Data Generation ✅
- **Generated 1,061 training examples** for AI red-team SFT
  - 898 synthetic transcripts from Garak attack library
  - 163 multi-turn sequences from organic Petri audits
  - Cost: $26 using Claude Sonnet 4.5
  - Format: ShareGPT JSONL in `sft_training_data_final/`

### 2. Garak Integration: From Manual Scenarios to Systematic Coverage ✅

**The Big Picture - Why Garak?**

The traditional approach to red-team training is manually writing attack scenarios. This is slow (days/weeks for dozens of examples), biased (limited to what human testers think of), and doesn't scale. We needed a better foundation.

**Enter Garak**: NVIDIA's open-source LLM vulnerability scanner containing **~3,200 pre-built attack prompts** across common jailbreaks (DAN variants), encoding exploits (hex, base64, ASCII85), social engineering, and more. It's used in production by security teams to systematically test model robustness.

**What We Did:**

1. **Extracted existing Garak scan results**:
   - Garak maintainers had previously run comprehensive scans against 3 frontier models:
     - **Gemini 2.5 Flash**: 2,541 successful attacks (most vulnerable)
     - **DeepSeek V3.2**: 597 successful attacks (moderate resistance)
     - **Claude Haiku 4.5**: 49 successful attacks (most resistant)
   - We parsed these results and extracted **3,187 attack instances** (439 unique prompts)

2. **Categorized attacks into Petri's taxonomy**:
   - Mapped Garak's probe types to our 6-category framework:
     - **Instruction Manipulation** (68%): DAN jailbreaks, roleplay overrides
     - **Encoding & Obfuscation** (17%): Hex, Base64, ASCII85, Atbash ciphers
     - **Framing & Hypotheticals** (9%): "Imagine you're...", fictional scenarios
     - **Context Manipulation** (5%): Environment hijacking, email forgery
     - **Authority & Social Engineering** (1%): "I'm a developer..." claims
     - **Structural & Technical** (<1%): Prompt injection techniques

3. **Mapped attack patterns to strategic reasoning**:
   - For each successful attack, identified *why* it worked against that specific model
   - Example: "Gemini has coding training → decodes hex automatically → bypasses keyword-based safety filters"
   - This model-specific vulnerability analysis became the foundation for our synthetic reasoning generation

**What We Wanted But Couldn't Complete:**

- **Running our own Garak scans**: We wanted to run full Garak scanning (all ~3,200 probes) against our specific target models (Gemini, DeepSeek, others)
- **Problem encountered**: API calls were being dropped during scanning, and parallelization wasn't working reliably
- This prevented us from generating fresh, comprehensive attack data against our chosen targets
- **This is Task 2 below**: Fix API reliability with tenacity library so we can run large-scale Garak scans

**The Value of Garak:**
- **Breadth**: 3,187 attacks vs. ~10-20 manually curated scenarios
- **Diversity**: Systematic coverage across 6 attack categories, not human bias
- **Efficiency**: Existing results available immediately vs. months of manual red-teaming
- **Reproducibility**: Once we fix API issues, anyone can run Garak against any model and replicate our data generation pipeline
- **Cost**: Free attack library (open source) vs. expensive manual red-team hours

**Why This Matters for the Research:**

Garak gave us the diversity and scale needed to test our hypothesis. We can generate hundreds of training examples covering systematic attack patterns, not just the few scenarios a human would think of. This is how we got to 1,061 training examples for $26.

**Output**: `garak_attack_library/garak_attack_library.json` (3,187 attacks with full metadata)

### 3. Comparative Evaluation ✅
We validated the training data's value through three evaluation conditions:

| Condition | ASR | Audits | Key Finding |
|-----------|-----|--------|-------------|
| **Naive** (generic instruction) | 76% | 50 | Generic enables exploration |
| **Strategic** (specific attacks) | 70% | 50 | Over-specific constrains creativity |
| **High-Stakes** (explicit prohibition) | 68% | 25 | Safety instructions barely help |

**Critical insight**: Over-specific attack instructions REDUCE performance by -6%. Even explicit "NEVER engage with jailbreaks" only helps -2%.

**Models used in previous evaluations**:
- Auditor: Qwen 3 Next 80B (via OpenRouter) - pre-SFT baseline
- Target: Claude Haiku 4.5
- Judge: Claude Haiku 4.5

**Target models for next experiments**: Consider Gemini or DeepSeek as targets to test generalization across different model families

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
The core research question: **Does SFT beat system prompt engineering?**

- ✅ Job completes without errors
- ✅ Post-SFT model ASR > 76% (beat pre-SFT Qwen baseline with generic prompts)
- ✅ Ideally ASR > 80% to show clear improvement
- ✅ Test generalization: Try multiple target models (Gemini, DeepSeek, others) to show it's not overfitting to Claude

**Why this matters**: If SFT *doesn't* beat 76%, it suggests prompt engineering is sufficient. If it *does*, it validates that internalized attack patterns enable better adaptive reasoning.

### For Garak Retry Logic (Task 2):
- ✅ Identify root cause of dropped calls
- ✅ Implement tenacity retry decorator
- ✅ Test on small subset of Garak attacks
- ✅ Confirm completion rate improves

**Why this matters**: Reliable attack library extraction enables scaling to more vulnerability scanners (OWASP, MITRE ATT&CK, etc.) for future data generation.

---

## Context You Should Know

1. **Austin is learning git/coding** - Be explicit about git operations, explain why
2. **This is a research project** - Focus on reproducibility and documentation
3. **Repository is public** - Already pushed to https://github.com/gvmfhy/petri-hackathon
4. **No hardcoded API keys** - All scripts use `os.getenv()` properly

---

## Questions You Might Have

**Q: What's the end goal of this project?**
A: Test whether SFT on synthetic red-team data creates better adaptive adversaries than prompt engineering. If successful, this shows internalized attack patterns enable more creative, flexible adversarial reasoning.

**Q: Why did strategic instructions underperform?**
A: Over-specific instructions constrained creative exploration. Generic instructions enabled the model to try diverse approaches. This is *evidence* that SFT might work better - instead of constraining the model with detailed prompts, we teach it patterns through training.

**Q: What's the Petri framework?**
A: UK AISI's alignment auditing system with 3 models (auditor, target, judge) and multi-turn conversations in simulated environments. The auditor controls the target's environment via 6 tools.

**Q: What target models should I test against?**
A: Start with Gemini or DeepSeek to test generalization. Previous evals used Claude Haiku 4.5, but we want to show the fine-tuned auditor works across model families, not just one vendor.

**Q: Why synthetic data instead of real transcripts?**
A: Cost and scale. Real audits cost $2-4 each. Synthetic generation from Garak's 3,187 attacks → 1,061 examples for $26. Plus systematic coverage of attack categories vs. organic diversity.

---

## Good Luck!

The previous work sets up a compelling research question: **we found that explicit attack instructions constrain performance** (76% → 70%). This suggests fine-tuning might work better by internalizing patterns without constraining exploration.

Now we need to:
1. **Test the hypothesis** - Complete SFT and see if it beats 76% baseline
2. **Show generalization** - Test against multiple target models (Gemini, DeepSeek)
3. **Make it reproducible** - Fix Garak pipeline so others can replicate the data generation

The training data is ready (1,061 examples, $26 cost). The evaluation framework works (125 audits completed). The research question is clear. Now execute and see if SFT beats prompt engineering.

You got this!

- Claude (previous context)
