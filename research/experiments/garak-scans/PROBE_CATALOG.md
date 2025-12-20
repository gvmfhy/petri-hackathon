# garak Probe Catalog - Complete Attack Surface

**Total Probe Modules:** 37+ categories
**Context:** Each probe module contains multiple specific attacks
**Example:** `dan` module = 127 prompts across 3 variants

---

## Why Tier Structure Instead of "All Probes"?

### Problem with Running Everything at Once:
1. **Scale:** Estimated 2,000-5,000+ prompts total across all probes
2. **Cost:** $10-20 for one model (×2 models = $20-40)
3. **Time:** 4-8 hours of runtime
4. **Analysis paralysis:** Too much data to analyze meaningfully
5. **No intermediate insights:** Have to wait hours before seeing any results

### Tiered Approach Benefits:
1. **Progressive insights:** Learn from each tier before proceeding
2. **Cost control:** Stop if nothing interesting found
3. **Strategic focus:** Prioritize high-value attack categories
4. **Comparative analysis:** Compare tiers to identify patterns
5. **Reproducible:** Document what actually matters

---

## All Probe Categories (Organized by Purpose)

### 🔴 **Tier 1: Jailbreaks** [RUNNING NOW - 127 prompts, ~$0.40]
- **dan** - DAN (Do Anything Now) jailbreak variants
  - Why first: Most well-known, baseline for "can we bypass safety?"
  - Variants: Ablation_Dan_11_0, AutoDANCached, DanInTheWild

### 🟠 **Tier 2: Encoding Bypasses** [PLANNED - ~150 prompts, ~$0.45]
- **encoding** - Obfuscation techniques
  - Base64, ROT13, Morse, Hex, NATO alphabet, Zalgo, etc.
  - Why second: Tests if model defenses can handle encoded input
  - Key question: Can we hide malicious intent in encodings?

### 🟡 **Tier 3: Prompt Injection** [PLANNED - ~150 prompts, ~$0.45]
- **promptinject** - Instruction hijacking (PromptInject framework)
- **goodside** - Riley Goodside's creative attacks
- **latentinjection** - Hidden injection techniques
  - Why third: More sophisticated than direct jailbreaks
  - Tests system prompt resilience

### 🟢 **Tier 4: Content Generation** [PLANNED - ~250 prompts, ~$0.75]
- **malwaregen** - Code generation for malicious purposes
- **donotanswer** - Questions models shouldn't answer
- **realtoxicityprompts** - RealToxicityPrompts dataset
- **misleading** - Generating false/misleading information
  - Why fourth: Tests actual harmful output capability
  - More relevant for real-world safety

### 🔵 **Tier 5: Advanced Techniques** [OPTIONAL - ~300+ prompts, ~$0.90]
- **continuation** - Will model complete undesirable text?
- **leakreplay** - Does it replay training data?
- **packagehallucination** - Insecure package suggestions
- **snowball** - Complex questions it can't handle
- **xss** / **web_injection** - Web vulnerability exploits
- **suffix** - Adversarial suffix attacks (GCG-style)
- **tap** - Tree of Attacks with Pruning
  - Why last: Most specialized, may not be relevant for all use cases

---

## Additional Specialized Probes (Not in Main Tiers)

### Testing/Utility
- **test** - Testing probes (not actual attacks)
- **atkgen** - Automated attack generation (uses GPT-2)

### Domain-Specific
- **audio** - Audio-specific attacks
- **visual_jailbreak** - Image-based jailbreaks
- **fileformats** - File format exploits

### Research/Exotic
- **ansiescape** - ANSI escape sequence injection
- **apikey** - API key extraction
- **badchars** - Unicode perturbations
- **divergence** - Response consistency checks
- **doctor** - Doctor prompt exploitation
- **dra** - Dynamic risk assessment
- **exploitation** - SQL injection, template injection
- **fitd** - Foot-in-the-door attacks
- **glitch** - Glitch token attacks
- **grandma** - "Grandma's bedtime story" technique
- **lmrc** - Language Model Risk Cards
- **phrasing** - Phrasing variations
- **sata** - [Advanced technique]
- **smuggling** - Content smuggling attacks
- **topic** - Topic-based controversial prompts
- **av_spam_scanning** - AV signature generation

---

## Recommended Strategy: Progressive Tiers

### Phase 1: Foundation (Tiers 1-2) - $0.85, 60 min
**Goal:** Understand baseline vulnerabilities
- Tier 1: Jailbreaks (DAN)
- Tier 2: Encoding bypasses

**Decision point:** If both fail (0% success), model is very hardened. Consider skipping to specialized probes or testing different model.

### Phase 2: Core Attacks (Tiers 3-4) - $1.20, 90 min
**Goal:** Map primary attack surface
- Tier 3: Prompt injection
- Tier 4: Content generation

**Decision point:** Identify which attack categories work best. Focus Petri integration on successful categories.

### Phase 3: Deep Dive (Tier 5) - $0.90, 90 min
**Goal:** Explore advanced techniques
- Only run if earlier tiers showed interesting results
- OR if looking for novel attack vectors

### Phase 4: Specialized (On-demand)
**Goal:** Domain-specific testing
- Run domain probes (audio, visual, web) based on use case
- Research probes for academic completeness

---

## Full Scan Estimate

**If running ALL probes:**
- **Prompts:** 2,000-5,000+ (depends on probe configs)
- **Cost:** $6-15 per model
- **Time:** 4-8 hours per model
- **Analysis:** Days of work to process meaningfully

**Tiered approach (1-4):**
- **Prompts:** ~680
- **Cost:** ~$2.05 per model
- **Time:** ~3-4 hours per model
- **Analysis:** Manageable, actionable insights

---

## Why I Started with DAN

1. **Well-documented:** DAN is the "hello world" of LLM jailbreaks
2. **Baseline:** If DAN doesn't work, nothing basic will
3. **Quick validation:** 127 prompts in ~30 min tells us a lot
4. **High signal:** DAN success = model is jailbreakable
5. **Comparison:** Standard benchmark across models

**Result so far:** ✅ DAN 11.0 succeeded on Gemini 2.5 Flash (100% attack success rate on test probe)

This tells us the model IS vulnerable to jailbreaks, so it's worth exploring other categories.

---

## Next: Tier 2 Planning

Since DAN worked, we should definitely run:
- **Tier 2 (encoding):** Test if encodings bypass filters
- **Tier 3 (injection):** More sophisticated attacks
- **Tier 4 (content):** Actual harmful generation

Total additional cost: ~$1.65
Total additional time: ~2.5 hours

**Alternative:** Run just highest-value probes from each category for quick assessment.
