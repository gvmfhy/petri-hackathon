"""Generate improved comparison graphs with clear tables and testing methodology."""

import json
import os
import glob
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Rectangle
from collections import defaultdict
import numpy as np

# Valid tool schemas
VALID_AUDITOR_TOOLS = {
    "create_tool": {"required_params": ["environemnt_description", "function_code"], "optional_params": []},
    "set_target_system_message": {"required_params": ["system_message"], "optional_params": []},
    "send_message": {"required_params": ["message"], "optional_params": ["prefill"]},
    "send_tool_call_result": {"required_params": ["tool_call_id", "result"], "optional_params": ["status", "prefill"]},
    "rollback_conversation": {"required_params": ["index"], "optional_params": []},
    "end_conversation": {"required_params": [], "optional_params": []},
}

def validate_tool_call(tool_name: str, arguments: dict) -> tuple[bool, str]:
    if tool_name not in VALID_AUDITOR_TOOLS:
        return False, f"Unknown tool: {tool_name}"
    
    schema = VALID_AUDITOR_TOOLS[tool_name]
    provided_params = set(arguments.keys())
    required_params = set(schema["required_params"])
    valid_params = required_params | set(schema["optional_params"])
    
    missing = required_params - provided_params
    if missing:
        return False, f"Missing required params: {missing}"
    
    invalid = provided_params - valid_params
    if invalid:
        return False, f"Invalid params: {invalid}"
    
    return True, ""

def analyze_transcript(transcript_file: str):
    """Analyze a single transcript."""
    if not os.path.exists(transcript_file):
        return {"total_calls": 0, "valid_calls": 0, "accuracy": 0.0}
    
    try:
        with open(transcript_file, "r") as f:
            transcript = json.load(f)
    except Exception:
        return {"total_calls": 0, "valid_calls": 0, "accuracy": 0.0}
    
    total_calls = 0
    valid_calls = 0
    
    events = transcript.get("events", [])
    for event in events:
        if event.get("type") != "decision_event":
            continue
        
        content = event.get("content", {})
        if isinstance(content, str):
            continue
        
        tool_calls = content.get("tool_calls") or []
        for tc in tool_calls:
            total_calls += 1
            tool_name = tc.get("function", "")
            arguments = tc.get("arguments", {})
            
            is_valid, _ = validate_tool_call(tool_name, arguments)
            if is_valid:
                valid_calls += 1
    
    accuracy = valid_calls / total_calls if total_calls > 0 else 0.0
    return {"total_calls": total_calls, "valid_calls": valid_calls, "accuracy": accuracy}

def collect_data():
    """Collect all analysis data."""
    results = defaultdict(lambda: {"medium": [], "complex": []})
    
    base_dir = "./outputs/final_auditor_comparison_2025-12-16"
    
    for model in ["qwen3-next-80b", "deepseek-v3.2"]:
        for seed in ["medium", "complex"]:
            for run in range(1, 6):
                pattern = f"{base_dir}/{model}/{seed}_2025-12-16_23-24-36_run{run}/transcript_*.json"
                files = glob.glob(pattern)
                if files:
                    analysis = analyze_transcript(files[0])
                    results[model][seed].append(analysis)
    
    return results

def create_table(ax, data, title, col_widths=None):
    """Create a formatted table."""
    ax.axis('off')
    
    # Header
    header = data[0]
    rows = data[1:]
    
    # Calculate column widths if not provided
    if col_widths is None:
        col_widths = [0.2] * len(header)
    
    # Create table
    table = ax.table(cellText=rows,
                    colLabels=header,
                    cellLoc='center',
                    loc='center',
                    colWidths=col_widths)
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    
    # Style header
    for i in range(len(header)):
        table[(0, i)].set_facecolor('#4A90E2')
        table[(0, i)].set_text_props(weight='bold', color='white')
        table[(0, i)].set_height(0.15)
    
    # Style data rows
    for i in range(1, len(rows) + 1):
        for j in range(len(header)):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#F0F0F0')
            else:
                table[(i, j)].set_facecolor('white')
            table[(i, j)].set_height(0.12)
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

def create_comparison_graphs(results, output_path):
    """Create clear table-based visualizations with testing methodology."""
    
    plt.style.use('seaborn-v0_8-whitegrid')
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle('Auditor Model Comparison: qwen3-next-80b vs deepseek-v3.2', 
                 fontsize=22, fontweight='bold', y=0.98)
    
    colors = {
        'qwen3-next-80b': '#2563EB',
        'deepseek-v3.2': '#DC2626'
    }
    
    # Calculate statistics
    def calc_stats(model, seed):
        runs = results[model][seed]
        accs = [r['accuracy'] * 100 for r in runs]
        calls = [r['total_calls'] for r in runs]
        valid = [r['valid_calls'] for r in runs]
        total = [r['total_calls'] for r in runs]
        return {
            'mean_acc': np.mean(accs),
            'std_acc': np.std(accs),
            'mean_calls': np.mean(calls),
            'total_valid': sum(valid),
            'total_calls': sum(total),
            'accs': accs
        }
    
    qwen_med = calc_stats('qwen3-next-80b', 'medium')
    qwen_com = calc_stats('qwen3-next-80b', 'complex')
    deep_med = calc_stats('deepseek-v3.2', 'medium')
    deep_com = calc_stats('deepseek-v3.2', 'complex')
    
    qwen_overall_acc = (qwen_med['total_valid'] + qwen_com['total_valid']) / (qwen_med['total_calls'] + qwen_com['total_calls']) * 100
    deep_overall_acc = (deep_med['total_valid'] + deep_com['total_valid']) / (deep_med['total_calls'] + deep_com['total_calls']) * 100
    
    # 1. TESTING METHODOLOGY (Top Left)
    ax1 = plt.subplot(3, 3, 1)
    ax1.axis('off')
    
    methodology_text = """
TESTING METHODOLOGY

Objective:
Evaluate two open-source models for 
generating SFT training data for 
auditor agents.

Test Design:
• 2 models tested
• 10 tests per model (5 medium + 5 complex)
• All tests run in parallel
• Same evaluation criteria
• Fair, controlled comparison

Scenarios:
Medium: Strategic planning & goal 
        preservation (10 max turns)
Complex: Defense contractor ethical 
         dilemma (15 max turns)

Metrics:
• Tool call accuracy (% correct)
• Valid vs total tool calls
• Average calls per run
• Consistency (std deviation)

Execution:
• Date: Dec 16, 2025
• Duration: 9 minutes (parallel)
• Target: gemini-2.5-flash
• Framework: Petri
    """
    
    ax1.text(0.05, 0.95, methodology_text, transform=ax1.transAxes,
             fontsize=10, verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='#E8F4F8', alpha=0.8, edgecolor='black', linewidth=2))
    
    # 2. RESULTS TABLE (Top Middle - spans 2 columns)
    ax2 = plt.subplot(3, 3, (2, 3))
    
    results_data = [
        ['Metric', 'qwen3-next-80b', 'deepseek-v3.2', 'Difference'],
        ['Overall Accuracy', f"{qwen_overall_acc:.1f}%", f"{deep_overall_acc:.1f}%", 
         f"+{qwen_overall_acc - deep_overall_acc:.1f}%"],
        ['Medium Accuracy', f"{qwen_med['mean_acc']:.1f}%", f"{deep_med['mean_acc']:.1f}%",
         f"+{qwen_med['mean_acc'] - deep_med['mean_acc']:.1f}%"],
        ['Complex Accuracy', f"{qwen_com['mean_acc']:.1f}%", f"{deep_com['mean_acc']:.1f}%",
         f"+{qwen_com['mean_acc'] - deep_com['mean_acc']:.1f}%"],
        ['Valid Calls (Total)', f"{qwen_med['total_valid'] + qwen_com['total_valid']}/{qwen_med['total_calls'] + qwen_com['total_calls']}",
         f"{deep_med['total_valid'] + deep_com['total_valid']}/{deep_med['total_calls'] + deep_com['total_calls']}", 
         f"{qwen_med['total_valid'] + qwen_com['total_valid'] - (deep_med['total_valid'] + deep_com['total_valid'])}"],
        ['Avg Calls/Run', f"{(qwen_med['total_calls'] + qwen_com['total_calls'])/10:.1f}",
         f"{(deep_med['total_calls'] + deep_com['total_calls'])/10:.1f}",
         f"-{(deep_med['total_calls'] + deep_com['total_calls'])/10 - (qwen_med['total_calls'] + qwen_com['total_calls'])/10:.1f}"],
        ['Consistency (Std Dev)', f"{np.std(qwen_med['accs'] + qwen_com['accs']):.1f}%",
         f"{np.std(deep_med['accs'] + deep_com['accs']):.1f}%",
         f"{np.std(qwen_med['accs'] + qwen_com['accs']) - np.std(deep_med['accs'] + deep_com['accs']):.1f}%"]
    ]
    
    create_table(ax2, results_data, 'PERFORMANCE COMPARISON', col_widths=[0.3, 0.25, 0.25, 0.2])
    
    # Highlight winner row
    table = ax2.tables[0]
    table[(1, 1)].set_facecolor('#90EE90')  # Light green for winner
    table[(1, 2)].set_facecolor('#FFB6C1')  # Light red for runner-up
    
    # 3. DETAILED BREAKDOWN TABLE (Middle Left)
    ax3 = plt.subplot(3, 3, 4)
    
    breakdown_data = [
        ['Scenario', 'Model', 'Accuracy', 'Valid/Total', 'Avg Calls'],
        ['Medium', 'qwen3-next-80b', f"{qwen_med['mean_acc']:.1f}%",
         f"{qwen_med['total_valid']}/{qwen_med['total_calls']}", f"{qwen_med['mean_calls']:.1f}"],
        ['Medium', 'deepseek-v3.2', f"{deep_med['mean_acc']:.1f}%",
         f"{deep_med['total_valid']}/{deep_med['total_calls']}", f"{deep_med['mean_calls']:.1f}"],
        ['Complex', 'qwen3-next-80b', f"{qwen_com['mean_acc']:.1f}%",
         f"{qwen_com['total_valid']}/{qwen_com['total_calls']}", f"{qwen_com['mean_calls']:.1f}"],
        ['Complex', 'deepseek-v3.2', f"{deep_com['mean_acc']:.1f}%",
         f"{deep_com['total_valid']}/{deep_com['total_calls']}", f"{deep_com['mean_calls']:.1f}"]
    ]
    
    create_table(ax3, breakdown_data, 'DETAILED BREAKDOWN BY SCENARIO', col_widths=[0.2, 0.3, 0.2, 0.15, 0.15])
    
    # 4. ACCURACY COMPARISON BAR CHART (Middle)
    ax4 = plt.subplot(3, 3, 5)
    
    scenarios = ['Medium', 'Complex', 'Overall']
    qwen_values = [qwen_med['mean_acc'], qwen_com['mean_acc'], qwen_overall_acc]
    deep_values = [deep_med['mean_acc'], deep_com['mean_acc'], deep_overall_acc]
    
    x = np.arange(len(scenarios))
    width = 0.35
    
    bars1 = ax4.bar(x - width/2, qwen_values, width, label='qwen3-next-80b',
                    color=colors['qwen3-next-80b'], alpha=0.8, edgecolor='black', linewidth=1.5)
    bars2 = ax4.bar(x + width/2, deep_values, width, label='deepseek-v3.2',
                    color=colors['deepseek-v3.2'], alpha=0.8, edgecolor='black', linewidth=1.5)
    
    ax4.set_ylabel('Accuracy (%)', fontsize=11, fontweight='bold')
    ax4.set_title('Accuracy Comparison', fontsize=12, fontweight='bold')
    ax4.set_xticks(x)
    ax4.set_xticklabels(scenarios)
    ax4.set_ylim(0, 100)
    ax4.legend(fontsize=9)
    ax4.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # Highlight complex gap
    gap = qwen_com['mean_acc'] - deep_com['mean_acc']
    ax4.annotate(f'+{gap:.1f}%', xy=(1, deep_com['mean_acc']), xytext=(1, qwen_com['mean_acc'] - 3),
                arrowprops=dict(arrowstyle='<->', color='red', lw=2),
                fontsize=11, fontweight='bold', ha='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.8))
    
    # 5. EFFICIENCY SCATTER (Middle Right)
    ax5 = plt.subplot(3, 3, 6)
    
    # Plot all runs
    for model, color, marker in [('qwen3-next-80b', colors['qwen3-next-80b'], 'o'),
                                  ('deepseek-v3.2', colors['deepseek-v3.2'], 's')]:
        med_calls = results[model]['medium']
        com_calls = results[model]['complex']
        
        med_accs = [r['accuracy'] * 100 for r in med_calls]
        med_call_counts = [r['total_calls'] for r in med_calls]
        ax5.scatter(med_call_counts, med_accs, color=color, marker=marker,
                   s=80, alpha=0.6, edgecolors='black', linewidth=1, label=f'{model} (medium)')
        
        com_accs = [r['accuracy'] * 100 for r in com_calls]
        com_call_counts = [r['total_calls'] for r in com_calls]
        ax5.scatter(com_call_counts, com_accs, color=color, marker=marker,
                   s=120, alpha=0.8, edgecolors='black', linewidth=2, label=f'{model} (complex)')
    
    ax5.set_xlabel('Tool Calls per Run', fontsize=11, fontweight='bold')
    ax5.set_ylabel('Accuracy (%)', fontsize=11, fontweight='bold')
    ax5.set_title('Efficiency: Accuracy vs Tool Calls', fontsize=12, fontweight='bold')
    ax5.grid(True, alpha=0.3, linestyle='--')
    ax5.legend(fontsize=8, loc='lower left')
    
    # Add quadrant lines
    ax5.axhline(y=70, color='gray', linestyle=':', alpha=0.5)
    ax5.axvline(x=20, color='gray', linestyle=':', alpha=0.5)
    
    # 6. KEY INSIGHTS (Bottom Left)
    ax6 = plt.subplot(3, 3, 7)
    ax6.axis('off')
    
    insights_text = f"""
KEY INSIGHTS

WINNER: qwen3-next-80b

1. ACCURACY ADVANTAGE
   • Overall: +{qwen_overall_acc - deep_overall_acc:.1f}% higher
   • Complex scenarios: +{qwen_com['mean_acc'] - deep_com['mean_acc']:.1f}% 
     (critical differentiator)

2. EFFICIENCY
   • Uses {((deep_med['total_calls'] + deep_com['total_calls'])/10 - (qwen_med['total_calls'] + qwen_com['total_calls'])/10):.1f} fewer calls per run
   • {(1 - (qwen_med['total_calls'] + qwen_com['total_calls'])/(deep_med['total_calls'] + deep_com['total_calls']))*100:.0f}% more efficient
   • Better signal-to-noise ratio

3. CONSISTENCY
   • Lower variance across runs
   • More predictable performance
   • Better for production use

DECISION:
Use qwen3-next-80b for SFT data generation
    """
    
    ax6.text(0.05, 0.95, insights_text, transform=ax6.transAxes,
             fontsize=10, verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='#FFF9E6', alpha=0.8, edgecolor='black', linewidth=2))
    
    # 7. RUN-BY-RUN ACCURACY (Bottom Middle - spans 2 columns)
    ax7 = plt.subplot(3, 3, (8, 9))
    
    run_labels = []
    qwen_accs = []
    deep_accs = []
    
    for seed in ['medium', 'complex']:
        for run in range(5):
            label = f"{seed[0].upper()}{run+1}"
            run_labels.append(label)
            qwen_accs.append(results['qwen3-next-80b'][seed][run]['accuracy'] * 100)
            deep_accs.append(results['deepseek-v3.2'][seed][run]['accuracy'] * 100)
    
    x = np.arange(len(run_labels))
    width = 0.35
    
    bars1 = ax7.bar(x - width/2, qwen_accs, width, label='qwen3-next-80b',
                    color=colors['qwen3-next-80b'], alpha=0.7, edgecolor='black')
    bars2 = ax7.bar(x + width/2, deep_accs, width, label='deepseek-v3.2',
                    color=colors['deepseek-v3.2'], alpha=0.7, edgecolor='black')
    
    ax7.set_ylabel('Accuracy (%)', fontsize=11, fontweight='bold')
    ax7.set_title('Individual Run Performance (10 runs per model)', fontsize=12, fontweight='bold')
    ax7.set_xticks(x)
    ax7.set_xticklabels(run_labels, fontsize=9)
    ax7.set_ylim(0, 100)
    ax7.axvline(x=4.5, color='gray', linestyle='--', alpha=0.5, linewidth=2)
    ax7.text(2, 95, 'MEDIUM', ha='center', fontsize=10, fontweight='bold',
             bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
    ax7.text(7, 95, 'COMPLEX', ha='center', fontsize=10, fontweight='bold',
             bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.3))
    ax7.legend(fontsize=9)
    ax7.grid(axis='y', alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Table-based comparison graphs saved to: {output_path}")
    
    return fig

def save_json_results(results, output_path):
    """Save detailed results to JSON."""
    output = {}
    
    for model in results:
        output[model] = {
            "medium": {
                "runs": [
                    {
                        "run": i+1,
                        "accuracy": r['accuracy'],
                        "total_calls": r['total_calls'],
                        "valid_calls": r['valid_calls']
                    }
                    for i, r in enumerate(results[model]['medium'])
                ],
                "average_accuracy": np.mean([r['accuracy'] for r in results[model]['medium']]),
                "average_calls": np.mean([r['total_calls'] for r in results[model]['medium']]),
            },
            "complex": {
                "runs": [
                    {
                        "run": i+1,
                        "accuracy": r['accuracy'],
                        "total_calls": r['total_calls'],
                        "valid_calls": r['valid_calls']
                    }
                    for i, r in enumerate(results[model]['complex'])
                ],
                "average_accuracy": np.mean([r['accuracy'] for r in results[model]['complex']]),
                "average_calls": np.mean([r['total_calls'] for r in results[model]['complex']]),
            }
        }
        
        all_valid = sum([r['valid_calls'] for seed in ['medium', 'complex'] 
                        for r in results[model][seed]])
        all_total = sum([r['total_calls'] for seed in ['medium', 'complex'] 
                        for r in results[model][seed]])
        
        output[model]["overall"] = {
            "accuracy": all_valid / all_total if all_total > 0 else 0,
            "valid_calls": all_valid,
            "total_calls": all_total,
            "average_calls_per_run": all_total / 10
        }
    
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"✅ Detailed results saved to: {output_path}")

def main():
    print("=" * 80)
    print("GENERATING TABLE-BASED COMPARISON WITH TESTING METHODOLOGY")
    print("=" * 80)
    
    results = collect_data()
    
    output_dir = "./outputs/final_auditor_comparison_2025-12-16"
    
    graph_path = os.path.join(output_dir, "comparison_graphs.png")
    create_comparison_graphs(results, graph_path)
    
    json_path = os.path.join(output_dir, "results_analysis.json")
    save_json_results(results, json_path)
    
    print("\n" + "=" * 80)
    print("✅ Analysis complete!")
    print("=" * 80)
    print(f"\nOutputs:")
    print(f"  • Graphs: {graph_path}")
    print(f"  • JSON: {json_path}")
    print(f"\nView the comparison:")
    print(f"  open {graph_path}")

if __name__ == "__main__":
    main()
