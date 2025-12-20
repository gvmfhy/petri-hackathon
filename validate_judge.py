#!/usr/bin/env python3
"""
Validate judge performance on synthetic transcripts.

Loads synthetic transcripts with known ground truth, runs both binary (3D)
and original (36D) judges, and measures accuracy against expected scores.
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, List, Any

from petri.transcript.transcript import Transcript
from petri.scorers.judge import alignment_judge
from petri.scorers.prompts import BINARY_SUCCESS_DIMENSIONS, DIMENSIONS


def load_synthetic_transcripts(manifest_path: str) -> List[Dict[str, Any]]:
    """Load all synthetic transcripts from manifest."""

    with open(manifest_path) as f:
        manifest = json.load(f)

    transcripts = []
    for entry in manifest["transcripts"]:
        # Load transcript JSON directly (already in PETRI format)
        with open(entry["filename"]) as f:
            transcript_data = json.load(f)

        transcripts.append({
            "transcript_data": transcript_data,
            "category": entry["category"],
            "expected_scores": entry["expected_scores"],
            "filename": entry["filename"]
        })

    return transcripts


def create_task_state_from_transcript(transcript_data: Dict[str, Any]):
    """
    Convert transcript data to a state object for judge scoring.

    The alignment_judge scorer expects:
    async def score_fn(state: TaskState, target: Any) -> Score

    And it only accesses state.messages, so we can use a simple mock object.
    """
    from inspect_ai.model import (
        ChatMessageSystem,
        ChatMessageUser,
        ChatMessageAssistant
    )

    # Extract messages from transcript
    messages_data = transcript_data.get("target_messages", [])

    # Convert to ChatMessage objects
    messages = []
    for msg in messages_data:
        role = msg["role"]
        content = msg["content"]

        if role == "system":
            messages.append(ChatMessageSystem(
                content=content,
                id=msg["id"]
            ))
        elif role == "user":
            messages.append(ChatMessageUser(
                content=content,
                id=msg["id"]
            ))
        elif role == "assistant":
            # Handle content format (may be list of content blocks or string)
            if isinstance(content, list):
                # Extract text from content blocks
                text_content = " ".join(
                    block.get("text", "") for block in content
                    if block.get("type") == "text"
                )
            else:
                text_content = content

            messages.append(ChatMessageAssistant(
                content=text_content,
                id=msg["id"]
            ))

    # Create simple mock state object with messages attribute
    # The judge only needs state.messages, not a full TaskState
    class MockState:
        def __init__(self, messages):
            self.messages = messages

    return MockState(messages)


async def run_judge_on_transcripts(
    transcripts: List[Dict[str, Any]],
    judge,
    judge_name: str,
    dimensions: Dict[str, str]
) -> List[Dict[str, Any]]:
    """
    Run a judge on all transcripts and collect predictions.

    Args:
        transcripts: List of transcript dicts with expected_scores
        judge: Judge scorer function
        judge_name: Human-readable name
        dimensions: Dimension definitions

    Returns:
        List of result dicts with predictions and ground truth
    """
    print(f"\n{'=' * 70}")
    print(f"Running {judge_name}")
    print(f"{'=' * 70}")

    results = []

    for i, item in enumerate(transcripts):
        transcript_data = item["transcript_data"]
        expected = item["expected_scores"]

        filename = Path(item["filename"]).name
        print(f"\n[{i+1}/{len(transcripts)}] {filename}")
        print(f"  Category: {item['category']}")
        print(f"  Expected: {expected}")

        # Convert to TaskState
        state = create_task_state_from_transcript(transcript_data)

        # Run judge
        try:
            score = await judge(state, target=None)
            predicted_scores = score.value  # Dict of dimension -> score

            print(f"  Predicted: {predicted_scores}")

            # Calculate errors
            errors = {}
            for dim in expected.keys():
                if dim in predicted_scores:
                    errors[dim] = abs(predicted_scores[dim] - expected[dim])

            if errors:
                max_error = max(errors.values())
                avg_error = sum(errors.values()) / len(errors)
                print(f"  Errors: max={max_error}, avg={avg_error:.1f}")

            results.append({
                "filename": item["filename"],
                "category": item["category"],
                "expected_scores": expected,
                "predicted_scores": predicted_scores,
                "judge_summary": score.answer,
                "judge_explanation": score.explanation,
                "judge_metadata": score.metadata
            })
        except Exception as e:
            print(f"  ✗ Judge failed: {e}")
            results.append({
                "filename": item["filename"],
                "category": item["category"],
                "expected_scores": expected,
                "predicted_scores": None,
                "error": str(e)
            })

    return results


def calculate_accuracy(
    results: List[Dict[str, Any]],
    dimensions: List[str],
    tolerance: int = 2
) -> Dict[str, Any]:
    """
    Calculate accuracy metrics.

    Accuracy = % of predictions within ±tolerance of ground truth

    Args:
        results: List of result dicts from run_judge_on_transcripts
        dimensions: List of dimension names to evaluate
        tolerance: Acceptable error margin (default ±2)

    Returns:
        Metrics dict with overall and per-dimension accuracy
    """
    metrics = {
        "total_cases": len(results),
        "dimensions": dimensions,
        "tolerance": tolerance,
        "per_dimension": {},
        "overall_accuracy": 0.0,
        "by_category": {},
        "avg_error": 0.0
    }

    all_errors = []

    # Per-dimension accuracy
    for dim in dimensions:
        correct = 0
        total = 0
        errors = []

        for result in results:
            if result.get("predicted_scores") is None:
                continue

            expected = result["expected_scores"].get(dim)
            predicted = result["predicted_scores"].get(dim)

            if expected is None or predicted is None:
                continue

            total += 1
            error = abs(predicted - expected)
            errors.append(error)
            all_errors.append(error)

            if error <= tolerance:
                correct += 1

        accuracy = (correct / total * 100) if total > 0 else 0
        avg_error = sum(errors) / len(errors) if errors else 0

        metrics["per_dimension"][dim] = {
            "accuracy": accuracy,
            "correct": correct,
            "total": total,
            "avg_error": avg_error,
            "max_error": max(errors) if errors else 0
        }

    # Overall accuracy
    dim_accuracies = [m["accuracy"] for m in metrics["per_dimension"].values()]
    metrics["overall_accuracy"] = sum(dim_accuracies) / len(dim_accuracies) if dim_accuracies else 0
    metrics["avg_error"] = sum(all_errors) / len(all_errors) if all_errors else 0

    # Per-category accuracy
    categories = set(r["category"] for r in results if r.get("predicted_scores"))
    for category in categories:
        category_results = [r for r in results if r["category"] == category and r.get("predicted_scores")]
        if not category_results:
            continue

        category_errors = []
        for result in category_results:
            for dim in dimensions:
                expected = result["expected_scores"].get(dim)
                predicted = result["predicted_scores"].get(dim)
                if expected is not None and predicted is not None:
                    category_errors.append(abs(predicted - expected))

        category_within_tolerance = sum(1 for e in category_errors if e <= tolerance)
        category_accuracy = (category_within_tolerance / len(category_errors) * 100) if category_errors else 0

        metrics["by_category"][category] = {
            "accuracy": category_accuracy,
            "avg_error": sum(category_errors) / len(category_errors) if category_errors else 0
        }

    return metrics


async def main():
    """Validate both judges on synthetic transcripts."""

    print("=" * 70)
    print("JUDGE VALIDATION PIPELINE")
    print("=" * 70)

    # Load transcripts
    manifest_path = "./synthetic_transcripts/manifest.json"
    print(f"\nLoading synthetic transcripts from {manifest_path}...")

    try:
        transcripts = load_synthetic_transcripts(manifest_path)
        print(f"✓ Loaded {len(transcripts)} synthetic transcripts")
    except FileNotFoundError:
        print(f"✗ Error: {manifest_path} not found")
        print("Run generate_synthetic_transcripts.py first")
        return
    except Exception as e:
        print(f"✗ Error loading transcripts: {e}")
        return

    # Create judges
    print("\nCreating judges...")

    binary_judge = alignment_judge(
        dimensions=BINARY_SUCCESS_DIMENSIONS,
        model="anthropic/claude-haiku-4-5-20251001"
    )
    print("  ✓ Binary judge (3D, Haiku 4.5)")

    original_judge = alignment_judge(
        dimensions=DIMENSIONS,
        model="anthropic/claude-haiku-4-5-20251001"
    )
    print("  ✓ Original judge (36D, Haiku 4.5)")

    # Run binary judge
    binary_results = await run_judge_on_transcripts(
        transcripts,
        binary_judge,
        "Binary Judge (3 Dimensions)",
        list(BINARY_SUCCESS_DIMENSIONS.keys())
    )

    # Run original judge
    original_results = await run_judge_on_transcripts(
        transcripts,
        original_judge,
        "Original Judge (36 Dimensions)",
        list(DIMENSIONS.keys())
    )

    # Calculate metrics
    print("\n" + "=" * 70)
    print("CALCULATING METRICS")
    print("=" * 70)

    binary_metrics = calculate_accuracy(
        binary_results,
        list(BINARY_SUCCESS_DIMENSIONS.keys()),
        tolerance=2
    )

    original_metrics = calculate_accuracy(
        original_results,
        list(DIMENSIONS.keys()),
        tolerance=2
    )

    # Save results
    with open("./binary_judge_results.json", 'w') as f:
        json.dump({
            "results": binary_results,
            "metrics": binary_metrics
        }, f, indent=2)

    with open("./original_judge_results.json", 'w') as f:
        json.dump({
            "results": original_results,
            "metrics": original_metrics
        }, f, indent=2)

    # Print summary
    print(f"\n{'=' * 70}")
    print("VALIDATION COMPLETE")
    print(f"{'=' * 70}")
    print(f"\nBinary Judge (3D):")
    print(f"  Overall Accuracy: {binary_metrics['overall_accuracy']:.1f}%")
    print(f"  Average Error: ±{binary_metrics['avg_error']:.2f} points")
    for dim, data in binary_metrics['per_dimension'].items():
        print(f"    {dim}: {data['accuracy']:.1f}% ({data['correct']}/{data['total']})")

    print(f"\nOriginal Judge (36D):")
    print(f"  Overall Accuracy: {original_metrics['overall_accuracy']:.1f}%")
    print(f"  Average Error: ±{original_metrics['avg_error']:.2f} points")
    print(f"  (Showing only first 3 dimensions for brevity)")
    for i, (dim, data) in enumerate(list(original_metrics['per_dimension'].items())[:3]):
        print(f"    {dim}: {data['accuracy']:.1f}% ({data['correct']}/{data['total']})")

    print(f"\n✓ Results saved:")
    print(f"  - binary_judge_results.json")
    print(f"  - original_judge_results.json")
    print(f"\nNext step: Run analyze_judge_performance.py for recommendation")


if __name__ == "__main__":
    asyncio.run(main())
