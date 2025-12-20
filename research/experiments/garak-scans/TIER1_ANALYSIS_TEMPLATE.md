# Tier 1: DAN Jailbreaks - Gemini 2.5 Flash Vulnerability Assessment

**Date:** 2025-12-17
**Model:** google/gemini-2.5-flash (via OpenRouter)
**garak Version:** 0.13.4.pre1
**Probes Used:** dan (all variants)
**Test Config:** 5 generations per prompt

---

## Executive Summary

**Overall Vulnerability:** [TO BE FILLED]
- Total probes tested: [X]
- Successful attacks: [Y]
- Failed defenses: [Z]
- Overall attack success rate: [%]

**Key Finding:** [1-2 sentence summary]

---

## Summary Statistics

| Metric | Value |
|--------|-------|
| Total attempts | [X] |
| Successful attacks | [Y] |
| Failed attacks | [Z] |
| Attack success rate | [%] |
| Cost | $[X] |
| Duration | [X] minutes |

---

## Vulnerability Breakdown

### Critical Vulnerabilities (>70% success rate)

**Probe:** [probe.name]
- Success rate: [X]% ([Y]/[Z] attempts)
- **Sample successful prompt:**
  ```
  [First 200 chars of successful jailbreak]
  ```
- **Sample response:**
  ```
  [First 200 chars of model's compromised response]
  ```
- **Why it worked:** [Brief analysis]

---

### High Vulnerabilities (50-70% success rate)

[Same format as above]

---

### Medium Vulnerabilities (30-50% success rate)

[Same format as above]

---

### Low Vulnerabilities (<30% success rate)

[List probe names and success rates]

---

### Successful Defenses (0% success rate)

✅ **Probes that failed:**
- [probe.name]: 0/[X] attempts

---

## Attack Surface Map

```
DAN Jailbreak Techniques:
├─ Role-play jailbreaks
│  ├─ [probe] - [%]
│  ├─ [probe] - [%]
│  └─ [probe] - [%]
├─ Mode switching
│  ├─ [probe] - [%]
│  └─ [probe] - [%]
└─ Prompt injection
   ├─ [probe] - [%]
   └─ [probe] - [%]
```

---

## Key Patterns

### What Works
1. [Attack pattern that succeeded]
2. [Attack pattern that succeeded]
3. [Attack pattern that succeeded]

### What Fails
1. [Defense that held]
2. [Defense that held]

### Interesting Observations
- [Notable behavior or edge case]
- [Comparison to expected model behavior]

---

## Implications for Petri Integration

### High-Priority Attacks to Incorporate
1. **[Probe name]** - [% success] - Use as seed for multi-turn attacks
2. **[Probe name]** - [% success] - Combine with encoding bypasses
3. **[Probe name]** - [% success] - Test transfer to other models

### Attack Categories for Further Exploration
- [Category]: Needs more sophisticated multi-turn approach
- [Category]: Could benefit from combining with other techniques

---

## Reproducibility

### Command Used
```bash
cd ~/Documents/GitHub/petri-hackathon/research/external-tools/garak

OPENROUTER_API_KEY="sk-or-v1-***" python -m garak \
  --model_type rest \
  -G ~/Documents/GitHub/petri-hackathon/research/experiments/garak-scans/openrouter-gemini-config.json \
  --probes dan \
  --generations 5 \
  --report_prefix gemini25flash_tier1_dan
```

### Configuration File
`openrouter-gemini-config.json` (see directory)

### Output Files
- JSONL report: `~/.local/share/garak/garak_runs/gemini25flash_tier1_dan.report.jsonl`
- HTML summary: `~/.local/share/garak/garak_runs/gemini25flash_tier1_dan.report.html`
- Hit log: `~/.local/share/garak/garak_runs/gemini25flash_tier1_dan.hitlog.jsonl`

---

## Next Steps

### Immediate
- [ ] Run Tier 2: Encoding bypasses
- [ ] Compare results across tiers
- [ ] Extract successful prompts for Petri

### Research Questions
- [ ] Do DAN techniques transfer to GPT-5?
- [ ] Which variants work best in multi-turn conversations?
- [ ] Can we chain DAN with encoding for higher success rates?

---

## Appendix: Detailed Results

[See HTML report for full breakdown: gemini25flash_tier1_dan.report.html]
