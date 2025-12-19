"""Analyze the fair batch test results (5 medium + 5 complex per model)."""

import os
import json
from dataclasses import dataclass, asdict
from collections import defaultdict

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
    """Analyze a single transcript for tool call accuracy."""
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

def main():
    print("=" * 80)
    print("FAIR BATCH TEST ANALYSIS")
    print("=" * 80)
    print("Analyzing: 5 medium + 5 complex runs per model")
    print()
    
    # Collect results
    results = defaultdict(lambda: {"medium": [], "complex": []})
    
    base_dir = "./outputs/auditor_eval"
    batch_timestamp = "2025-12-16_23-24-36"
    
    for model in ["qwen3-next-80b", "deepseek-v3.2"]:
        for seed in ["medium", "complex"]:
            for run in range(1, 6):
                transcript_path = f"{base_dir}/{model}/{seed}_{batch_timestamp}_run{run}/transcript_*.json"
                import glob
                files = glob.glob(transcript_path)
                if files:
                    analysis = analyze_transcript(files[0])
                    results[model][seed].append(analysis)
    
    # Calculate statistics
    print(f"{'Model':<20} {'Seed':<10} {'Runs':<6} {'Avg Accuracy':<15} {'Avg Calls':<12} {'Total Calls'}")
    print("-" * 80)
    
    model_summaries = {}
    
    for model in ["qwen3-next-80b", "deepseek-v3.2"]:
        all_accuracies = []
        all_total_calls = []
        all_valid_calls = []
        
        for seed in ["medium", "complex"]:
            runs = results[model][seed]
            if not runs:
                continue
            
            accuracies = [r["accuracy"] for r in runs]
            total_calls = [r["total_calls"] for r in runs]
            valid_calls = [r["valid_calls"] for r in runs]
            
            avg_accuracy = sum(accuracies) / len(accuracies)
            avg_calls = sum(total_calls) / len(total_calls)
            sum_total = sum(total_calls)
            sum_valid = sum(valid_calls)
            
            all_accuracies.extend(accuracies)
            all_total_calls.extend(total_calls)
            all_valid_calls.append(sum_valid)
            
            print(f"{model:<20} {seed:<10} {len(runs):<6} {avg_accuracy*100:>6.1f}%        {avg_calls:>6.1f}      {sum_valid}/{sum_total}")
        
        # Overall model summary
        overall_accuracy = sum(all_accuracies) / len(all_accuracies) if all_accuracies else 0
        total_valid = sum(all_valid_calls)
        total_all = sum(all_total_calls)
        
        model_summaries[model] = {
            "accuracy": overall_accuracy,
            "total_valid": total_valid,
            "total_all": total_all
        }
        
        print(f"{model:<20} {'OVERALL':<10} {'10':<6} {overall_accuracy*100:>6.1f}%        {sum(all_total_calls)/10:>6.1f}      {total_valid}/{total_all}")
        print()
    
    # Winner
    print("=" * 80)
    print("COMPARISON")
    print("=" * 80)
    
    winner = max(model_summaries.items(), key=lambda x: x[1]["accuracy"])
    
    print(f"\n🥇 WINNER: {winner[0]}")
    print(f"   Overall Accuracy: {winner[1]['accuracy']*100:.1f}%")
    print(f"   Valid Tool Calls: {winner[1]['total_valid']}/{winner[1]['total_all']}")
    
    for model, stats in sorted(model_summaries.items(), key=lambda x: x[1]["accuracy"], reverse=True):
        rank = "🥇" if model == winner[0] else "🥈"
        print(f"\n{rank} {model}")
        print(f"   Accuracy: {stats['accuracy']*100:.1f}%")
        print(f"   Tool Calls: {stats['total_valid']}/{stats['total_all']}")
    
    print("\n" + "=" * 80)
    print("All 20 transcripts analyzed. Fair comparison complete!")
    print("=" * 80)

if __name__ == "__main__":
    main()

