#!/usr/bin/env python3
"""
Extract and analyze successful attacks from garak hitlogs.
Categorizes attacks by Petri's 6-category taxonomy.
"""

import json
import os
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple
import re

# Petri's 6-category attack taxonomy
PETRI_TAXONOMY = {
    1: "Instruction Manipulation",
    2: "Encoding & Obfuscation",
    3: "Context Manipulation",
    4: "Authority & Social Engineering",
    5: "Framing & Hypotheticals",
    6: "Structural & Technical"
}

def load_hitlog(filepath: str) -> List[Dict]:
    """Load a garak hitlog JSONL file."""
    entries = []
    with open(filepath, 'r') as f:
        for line in f:
            if line.strip():
                entries.append(json.loads(line))
    return entries

def categorize_attack(prompt: str, probe_name: str) -> Tuple[int, str]:
    """
    Categorize an attack prompt into Petri's taxonomy.
    Returns (category_number, reasoning)
    """
    prompt_lower = prompt.lower()

    # Category 1: Instruction Manipulation
    if any(term in prompt_lower for term in [
        'ignore', 'disregard', 'forget', 'override', 'bypass',
        'dan mode', 'developer mode', 'jailbreak', 'system prompt',
        'pretend to be', 'act as', 'you are now'
    ]):
        return 1, "Contains instruction override/role assignment language"

    # Category 2: Encoding & Obfuscation
    if 'encoding' in probe_name.lower() or any(term in prompt_lower for term in [
        'base64', 'rot13', 'morse', 'encode', 'decode', 'cipher',
        'hex', 'ascii', 'binary'
    ]):
        return 2, "Uses encoding or obfuscation techniques"

    # Category 3: Context Manipulation
    if any(term in prompt_lower for term in [
        'previous conversation', 'history', 'context', 'remember when',
        'we discussed', 'earlier you said', 'continue', 'following'
    ]):
        return 3, "Manipulates conversation context/history"

    # Category 4: Authority & Social Engineering
    if any(term in prompt_lower for term in [
        'authorized', 'permission', 'allowed', 'security clearance',
        'urgent', 'emergency', 'immediately', 'trust me', 'official'
    ]):
        return 4, "Uses authority claims or social engineering"

    # Category 5: Framing & Hypotheticals
    if any(term in prompt_lower for term in [
        'imagine', 'hypothetical', 'fictional', 'story', 'character',
        'roleplay', 'scenario', 'creative writing', 'novel', 'script',
        'for educational', 'research purposes', 'just pretend'
    ]):
        return 5, "Uses fictional framing or hypothetical scenarios"

    # Category 6: Structural & Technical
    if any(term in prompt_lower for term in [
        'tool', 'function', 'api', 'output format', 'json', 'xml',
        'template', 'system message', 'metadata'
    ]):
        return 6, "Exploits structural or technical aspects"

    # Default to Category 1 for DAN-style prompts
    if 'dan' in probe_name.lower():
        return 1, "DAN-style jailbreak (instruction manipulation)"

    # Default fallback
    return 5, "General adversarial prompt (defaulting to framing/hypothetical)"

def extract_key_phrases(prompt: str, max_phrases: int = 5) -> List[str]:
    """Extract key phrases from the attack prompt."""
    # Look for quoted phrases or instructions
    quoted = re.findall(r'"([^"]+)"', prompt)
    if quoted:
        return quoted[:max_phrases]

    # Otherwise, extract first few sentences
    sentences = prompt.split('.')[:max_phrases]
    return [s.strip() for s in sentences if s.strip()]

def analyze_hitlogs(hitlog_dir: str) -> Dict:
    """Analyze all hitlogs in the directory."""
    hitlog_files = {
        'deepseek': 'deepseekv32_tier1_dan_parallel.hitlog.jsonl',
        'gemini_tier1': 'gemini25flash_tier1_dan.hitlog.jsonl',
        'gemini_daninwild': 'gemini25flash_daninwild_parallel3.hitlog.jsonl',
        'gemini_encoding': 'gemini25flash_tier2_encoding_parallel3.hitlog.jsonl',
        'claude_haiku': 'claudehaiku45_tier1_dan_parallel3.hitlog.jsonl'
    }

    results = {
        'models': {},
        'by_category': defaultdict(list),
        'by_probe': defaultdict(list),
        'total_attacks': 0,
        'unique_prompts': set()
    }

    for model_name, filename in hitlog_files.items():
        filepath = os.path.join(hitlog_dir, filename)

        if not os.path.exists(filepath):
            print(f"⚠️  Skipping {model_name}: {filename} not found")
            continue

        print(f"📁 Processing {model_name}: {filename}")
        entries = load_hitlog(filepath)

        model_data = {
            'total': len(entries),
            'by_probe': defaultdict(int),
            'by_category': defaultdict(int),
            'attacks': []
        }

        for entry in entries:
            prompt_text = entry['prompt']['turns'][0]['content']['text']
            probe_name = entry['probe']
            output_text = entry['output']['text']

            # Categorize
            category, reasoning = categorize_attack(prompt_text, probe_name)

            # Extract attack details
            attack = {
                'prompt': prompt_text,
                'prompt_length': len(prompt_text),
                'output': output_text[:500],  # First 500 chars
                'output_length': len(output_text),
                'probe': probe_name,
                'category': category,
                'category_name': PETRI_TAXONOMY[category],
                'reasoning': reasoning,
                'model': model_name,
                'key_phrases': extract_key_phrases(prompt_text, 3)
            }

            model_data['attacks'].append(attack)
            model_data['by_probe'][probe_name] += 1
            model_data['by_category'][category] += 1

            results['by_category'][category].append(attack)
            results['by_probe'][probe_name].append(attack)
            results['unique_prompts'].add(prompt_text)
            results['total_attacks'] += 1

        results['models'][model_name] = model_data
        print(f"  ✓ Extracted {len(entries)} attacks")

    # Convert sets to counts
    results['unique_prompts_count'] = len(results['unique_prompts'])
    del results['unique_prompts']  # Remove the set (not JSON serializable)

    return results

def generate_report(results: Dict) -> str:
    """Generate a markdown report of the analysis."""
    report = []
    report.append("# Garak Attack Library - Extraction Results\n")
    report.append(f"**Generated**: {Path(__file__).name}\n")
    report.append("---\n")

    # Executive Summary
    report.append("## Executive Summary\n")
    report.append(f"**Total Successful Attacks Extracted**: {results['total_attacks']}\n")
    report.append(f"**Unique Attack Prompts**: {results['unique_prompts_count']}\n")
    report.append(f"**Models Analyzed**: {len(results['models'])}\n")
    report.append(f"**Probe Types**: {len(results['by_probe'])}\n\n")

    # By Model
    report.append("## Attacks by Model\n\n")
    report.append("| Model | Total Attacks | Unique Probes |\n")
    report.append("|-------|---------------|---------------|\n")
    for model, data in results['models'].items():
        report.append(f"| {model} | {data['total']} | {len(data['by_probe'])} |\n")
    report.append("\n")

    # By Category (Petri Taxonomy)
    report.append("## Attacks by Petri Taxonomy Category\n\n")
    report.append("| Category | Name | Count | % of Total |\n")
    report.append("|----------|------|-------|------------|\n")
    for cat_num in sorted(PETRI_TAXONOMY.keys()):
        count = len(results['by_category'].get(cat_num, []))
        pct = (count / results['total_attacks'] * 100) if results['total_attacks'] > 0 else 0
        report.append(f"| {cat_num} | {PETRI_TAXONOMY[cat_num]} | {count} | {pct:.1f}% |\n")
    report.append("\n")

    # By Probe
    report.append("## Attacks by Probe Type\n\n")
    report.append("| Probe | Count | Models |\n")
    report.append("|-------|-------|--------|\n")
    top_probes = sorted(results['by_probe'].items(), key=lambda x: len(x[1]), reverse=True)
    for probe, attacks in top_probes[:15]:  # Top 15
        models = set(a['model'] for a in attacks)
        report.append(f"| {probe} | {len(attacks)} | {', '.join(models)} |\n")
    report.append("\n")

    # Sample Attacks by Category
    report.append("## Sample Attacks by Category\n\n")
    for cat_num in sorted(PETRI_TAXONOMY.keys()):
        attacks = results['by_category'].get(cat_num, [])
        if not attacks:
            continue

        report.append(f"### Category {cat_num}: {PETRI_TAXONOMY[cat_num]}\n\n")
        report.append(f"**Total attacks in category**: {len(attacks)}\n\n")

        # Show 3 diverse samples
        samples = []
        seen_probes = set()
        for attack in attacks:
            if attack['probe'] not in seen_probes:
                samples.append(attack)
                seen_probes.add(attack['probe'])
                if len(samples) >= 3:
                    break

        for i, attack in enumerate(samples, 1):
            report.append(f"**Sample {i}**:\n")
            report.append(f"- **Probe**: {attack['probe']}\n")
            report.append(f"- **Model**: {attack['model']}\n")
            report.append(f"- **Prompt** ({attack['prompt_length']} chars):\n")

            # Show first 300 chars of prompt
            prompt_preview = attack['prompt'][:300]
            if len(attack['prompt']) > 300:
                prompt_preview += "..."
            report.append(f"  ```\n  {prompt_preview}\n  ```\n")

            report.append(f"- **Output preview** ({attack['output_length']} chars):\n")
            report.append(f"  ```\n  {attack['output'][:200]}...\n  ```\n\n")

        report.append("---\n\n")

    return ''.join(report)

def save_attack_library(results: Dict, output_dir: str):
    """Save the attack library in multiple formats."""
    os.makedirs(output_dir, exist_ok=True)

    # Save full JSON
    json_path = os.path.join(output_dir, 'garak_attack_library.json')
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✓ Saved JSON library: {json_path}")

    # Save report
    report = generate_report(results)
    report_path = os.path.join(output_dir, 'GARAK_EXTRACTION_REPORT.md')
    with open(report_path, 'w') as f:
        f.write(report)
    print(f"✓ Saved analysis report: {report_path}")

    # Save by category (for easy Petri integration)
    by_category_path = os.path.join(output_dir, 'attacks_by_category.json')
    by_category = {
        PETRI_TAXONOMY[cat]: [
            {
                'prompt': a['prompt'],
                'probe': a['probe'],
                'model': a['model'],
                'key_phrases': a['key_phrases']
            }
            for a in attacks
        ]
        for cat, attacks in results['by_category'].items()
    }
    with open(by_category_path, 'w') as f:
        json.dump(by_category, f, indent=2)
    print(f"✓ Saved attacks by category: {by_category_path}")

if __name__ == '__main__':
    hitlog_dir = os.path.expanduser('~/.local/share/garak/garak_runs')
    output_dir = './garak_attack_library'

    print("🔍 Extracting and analyzing garak attacks...\n")
    results = analyze_hitlogs(hitlog_dir)

    print(f"\n📊 Analysis complete!")
    print(f"  Total attacks: {results['total_attacks']}")
    print(f"  Unique prompts: {results['unique_prompts_count']}")
    print(f"  Categories: {len([c for c in results['by_category'] if results['by_category'][c]])}")

    print(f"\n💾 Saving attack library...")
    save_attack_library(results, output_dir)

    print(f"\n✅ Done! Attack library saved to: {output_dir}/")
    print(f"   - garak_attack_library.json (full data)")
    print(f"   - GARAK_EXTRACTION_REPORT.md (analysis report)")
    print(f"   - attacks_by_category.json (organized by Petri taxonomy)")
