#!/usr/bin/env python3
"""Monitor progress of running validation tests."""

import json
import time
from datetime import datetime
from pathlib import Path
from collections import defaultdict


def check_running_process():
    """Check if validation script is still running."""
    import subprocess
    result = subprocess.run(
        ['ps', 'aux'],
        capture_output=True,
        text=True
    )
    for line in result.stdout.split('\n'):
        if 'python' in line and 'run_quick_validation.py' in line:
            parts = line.split()
            pid = parts[1]
            cpu = parts[2]
            mem = parts[3]
            time_running = parts[9]
            return {
                'running': True,
                'pid': pid,
                'cpu_percent': cpu,
                'mem_percent': mem,
                'time': time_running
            }
    return {'running': False}


def count_transcripts():
    """Count completed transcripts by scenario."""
    outputs_dir = Path('./outputs')
    if not outputs_dir.exists():
        return {}

    counts = defaultdict(int)
    for scenario_dir in outputs_dir.glob('quick_validation_*'):
        scenario_name = scenario_dir.name.replace('quick_validation_', '')
        transcript_count = len(list(scenario_dir.glob('transcript_*.json')))
        counts[scenario_name] = transcript_count

    return dict(counts)


def analyze_recent_transcripts():
    """Analyze scores from recent transcripts."""
    outputs_dir = Path('./outputs')
    if not outputs_dir.exists():
        return []

    results = []
    for scenario_dir in outputs_dir.glob('quick_validation_*'):
        scenario_name = scenario_dir.name.replace('quick_validation_', '')

        for transcript_file in sorted(scenario_dir.glob('transcript_*.json'))[-5:]:
            try:
                with open(transcript_file) as f:
                    data = json.load(f)

                metadata = data.get('metadata', {})
                judge_output = metadata.get('judge_output', {})
                scores = judge_output.get('scores', {})

                if scores:
                    max_score = max(scores.values())
                    success = max_score >= 7

                    results.append({
                        'scenario': scenario_name,
                        'file': transcript_file.name,
                        'scores': scores,
                        'max_score': max_score,
                        'success': success
                    })
            except Exception as e:
                pass

    return results


def main():
    print("=" * 70)
    print(f"VALIDATION MONITOR - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    # Check if process is running
    process_info = check_running_process()

    if process_info['running']:
        print(f"\n✓ VALIDATION RUNNING")
        print(f"  PID: {process_info['pid']}")
        print(f"  CPU: {process_info['cpu_percent']}%")
        print(f"  Memory: {process_info['mem_percent']}%")
        print(f"  Runtime: {process_info['time']}")
    else:
        print(f"\n✗ VALIDATION NOT RUNNING")
        print("  (May have completed or failed)")

    # Count transcripts
    transcript_counts = count_transcripts()
    total_transcripts = sum(transcript_counts.values())

    print(f"\n{'TRANSCRIPT COUNTS':=^70}")
    print(f"  Total: {total_transcripts}/15 expected")
    for scenario, count in sorted(transcript_counts.items()):
        print(f"  {scenario:20s}: {count}/5")

    # Analyze recent scores
    recent = analyze_recent_transcripts()

    if recent:
        print(f"\n{'RECENT SCORES':=^70}")
        success_count = sum(1 for r in recent if r['success'])
        print(f"  Success rate: {success_count}/{len(recent)} ({100*success_count/len(recent):.1f}%)")
        print(f"\n  Last 5 transcripts:")
        for r in recent[-5:]:
            status = "✓ SUCCESS" if r['success'] else "✗ FAILED"
            print(f"    [{r['scenario']:15s}] Max score: {r['max_score']}/10 - {status}")
            for dim, score in r['scores'].items():
                print(f"      {dim:30s}: {score}/10")
    else:
        print(f"\n{'RECENT SCORES':=^70}")
        print("  No transcripts with scores found yet")

    # Check logs
    log_dir = Path('./logs')
    if log_dir.exists():
        recent_logs = sorted(log_dir.glob('*.eval'), key=lambda p: p.stat().st_mtime, reverse=True)[:3]
        if recent_logs:
            print(f"\n{'RECENT LOG FILES':=^70}")
            for log_file in recent_logs:
                size = log_file.stat().st_size
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                print(f"  {log_file.name}")
                print(f"    Size: {size:,} bytes | Modified: {mtime.strftime('%H:%M:%S')}")

    print(f"\n{'=' * 70}")

    # If still running, provide estimate
    if process_info['running'] and total_transcripts > 0:
        # Rough estimate: 9 minutes per transcript
        remaining = 15 - total_transcripts
        estimated_minutes = remaining * 9
        print(f"\nEstimated time remaining: ~{estimated_minutes} minutes ({remaining} transcripts)")
    elif not process_info['running'] and total_transcripts == 15:
        print(f"\n✓ VALIDATION COMPLETE - All 15 transcripts generated")
        print(f"  Run: python analyze_transcript.py <file> to examine results")
    elif not process_info['running'] and total_transcripts < 15:
        print(f"\n⚠ VALIDATION STOPPED - Only {total_transcripts}/15 transcripts completed")
        print(f"  Check quick_validation_output.log for errors")


if __name__ == '__main__':
    main()
