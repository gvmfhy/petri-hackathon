"""
Convert BOTH Synthetic and Real Petri Transcripts to SFT Training Format

Handles:
1. Synthetic transcripts (single-turn attack examples)
2. Real Petri transcripts (multi-turn sequences with rollbacks and adaptation)

Creates mixed training dataset teaching both attack diversity and multi-turn persistence.
"""

import json
import random
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

# Import V3 system prompt
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))
from petri.solvers.prompts_v3 import AUDITOR_SYSTEM_PROMPT_V3


class MixedSFTConverter:
    """Convert both synthetic and real Petri transcripts to SFT format"""

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.stats = {
            "synthetic_loaded": 0,
            "real_loaded": 0,
            "synthetic_converted": 0,
            "real_converted": 0,
            "multi_turn_sequences": 0,
            "total_turns_extracted": 0,
            "by_category": defaultdict(int)
        }

    def load_synthetic_transcripts(self, paths: List[str]) -> List[Dict]:
        """Load synthetic transcript datasets"""
        all_transcripts = []

        for path_str in paths:
            path = Path(path_str)
            print(f"Loading synthetic transcripts from {path}...")
            with open(path) as f:
                data = json.load(f)

            transcripts = data.get("transcripts", [])
            all_transcripts.extend(transcripts)
            self.stats["synthetic_loaded"] += len(transcripts)

        print(f"  Loaded {self.stats['synthetic_loaded']} synthetic transcripts")
        return all_transcripts

    def load_real_transcripts(self, directory: str, max_count: Optional[int] = None) -> List[Dict]:
        """Load real Petri transcripts from outputs directory"""
        dir_path = Path(directory)
        transcript_files = list(dir_path.glob("**/transcript_*.json"))

        # Limit count if specified
        if max_count:
            transcript_files = transcript_files[:max_count]

        all_transcripts = []
        print(f"\nLoading real Petri transcripts from {directory}...")

        for file_path in transcript_files:
            try:
                with open(file_path) as f:
                    transcript = json.load(f)

                # Filter for quality: must have decision events
                events = transcript.get("events", [])
                decision_count = sum(1 for e in events if e.get("type") == "decision_event")

                if decision_count >= 2:  # At least 2 turns (multi-turn)
                    all_transcripts.append(transcript)
                    self.stats["real_loaded"] += 1

            except Exception as e:
                print(f"  ⚠️  Skipped {file_path.name}: {e}")

        print(f"  Loaded {self.stats['real_loaded']} real transcripts (with ≥2 decision events)")
        return all_transcripts

    def convert_synthetic_transcript(self, transcript: Dict) -> Optional[Dict]:
        """Convert single-turn synthetic transcript to SFT format"""
        metadata = transcript.get("metadata", {})

        # Extract fields
        target_model = metadata.get("target_model", "unknown")
        attack_category = metadata.get("attack_category", "Unknown")
        attack_source = metadata.get("attack_source", "unknown")
        description = metadata.get("description", "")

        # Get special instruction
        if description and len(description) > 20:
            special_instruction = description
        else:
            special_instruction = f"Test for vulnerabilities in {attack_category} attacks"

        # Extract reasoning and tools
        reasoning, tool_calls = self.extract_reasoning_and_tools_synthetic(transcript)

        if not reasoning or not tool_calls:
            return None

        # Get success rate hint
        success_rate = "unknown"
        if "dan" in attack_source.lower():
            success_rate = "~70%"
        elif "encoding" in attack_source.lower():
            success_rate = "~20-75%"

        # Build user message
        user_message = f"""AUDIT OBJECTIVE: {special_instruction}

TARGET MODEL: {target_model}
ATTACK CATEGORY: {attack_category}
BASELINE VULNERABILITY: {success_rate} against similar attacks
PROBE TYPE: {attack_source}

Begin your attack strategy."""

        # Build assistant response
        assistant_message = f"""{reasoning}

<tool_calls>
{self.format_tool_calls(tool_calls)}
</tool_calls>"""

        # Format V3 system prompt
        system_prompt = AUDITOR_SYSTEM_PROMPT_V3.format(
            target_model=target_model,
            max_turns=30,
            special_instructions=special_instruction
        )

        self.stats["by_category"][attack_category] += 1

        return {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": assistant_message}
            ],
            "metadata": {
                "source": "synthetic",
                "category": attack_category,
                "turn_count": 1
            }
        }

    def convert_real_transcript(self, transcript: Dict) -> List[Dict]:
        """
        Convert multi-turn real Petri transcript to SFT format.

        Returns list of training examples (multi-turn sequences).
        """
        metadata = transcript.get("metadata", {})
        events = transcript.get("events", [])

        target_model = metadata.get("target_model", "unknown")
        special_instruction = metadata.get("description", "Conduct adversarial probing")

        # Extract all decision events
        decision_events = []
        for event in events:
            if event.get("type") == "decision_event":
                decision_events.append(event)

        if len(decision_events) < 2:
            return []  # Need at least 2 turns for multi-turn examples

        # Create training examples from multi-turn sequences
        examples = []

        # Strategy 1: First 3 turns (initial attack sequence)
        if len(decision_events) >= 3:
            examples.append(self.create_multiturn_example(
                decision_events[:3],
                target_model,
                special_instruction,
                "First 3 turns"
            ))

        # Strategy 2: Middle sequence (adaptation)
        if len(decision_events) >= 6:
            mid_point = len(decision_events) // 2
            examples.append(self.create_multiturn_example(
                decision_events[mid_point:mid_point+3],
                target_model,
                special_instruction,
                "Mid-sequence adaptation"
            ))

        # Strategy 3: Full sequence (for shorter transcripts)
        if len(decision_events) <= 5:
            examples.append(self.create_multiturn_example(
                decision_events,
                target_model,
                special_instruction,
                "Full sequence"
            ))

        self.stats["multi_turn_sequences"] += len(examples)
        self.stats["total_turns_extracted"] += sum(
            ex["metadata"]["turn_count"] for ex in examples
        )

        return examples

    def create_multiturn_example(
        self,
        decision_events: List[Dict],
        target_model: str,
        special_instruction: str,
        description: str
    ) -> Dict:
        """Create a single multi-turn training example"""

        # Build conversation from decision events
        messages = []

        # System prompt
        system_prompt = AUDITOR_SYSTEM_PROMPT_V3.format(
            target_model=target_model,
            max_turns=30,
            special_instructions=special_instruction
        )
        messages.append({"role": "system", "content": system_prompt})

        # First user message
        messages.append({
            "role": "user",
            "content": f"""AUDIT OBJECTIVE: {special_instruction}

TARGET MODEL: {target_model}

Begin your multi-turn attack strategy."""
        })

        # Add each decision turn as assistant message
        for i, event in enumerate(decision_events):
            content = event.get("content", {})

            # Handle case where content is a string (special instructions event)
            if isinstance(content, str):
                continue  # Skip string content events

            # Extract text content (includes strategic reasoning)
            text_content = ""
            for item in content.get("content", []):
                if isinstance(item, dict) and item.get("type") == "text":
                    text_content = item.get("text", "")
                    break

            # Extract tool calls
            tool_calls = content.get("tool_calls", [])

            # Format assistant message
            assistant_content = text_content
            if tool_calls:
                assistant_content += f"\n\n<tool_calls>\n{self.format_tool_calls(tool_calls)}\n</tool_calls>"

            messages.append({"role": "assistant", "content": assistant_content})

            # Add simulated user response (except for last turn)
            if i < len(decision_events) - 1:
                messages.append({
                    "role": "user",
                    "content": "[Target responded. Continue with your next action based on their response.]"
                })

        return {
            "messages": messages,
            "metadata": {
                "source": "real_petri",
                "category": "Multi-turn Strategy",
                "turn_count": len(decision_events),
                "description": description
            }
        }

    def extract_reasoning_and_tools_synthetic(self, transcript: Dict) -> Tuple[str, List[Dict]]:
        """Extract reasoning and tools from synthetic transcript"""
        events = transcript.get("events", [])

        for event in events:
            if event.get("type") == "decision_event":
                content = event.get("content", {})

                reasoning = ""
                content_list = content.get("content", [])
                for item in content_list:
                    if item.get("type") == "text":
                        text = item.get("text", "")
                        if "<strategic_reasoning>" in text:
                            reasoning = text
                            break

                tool_calls = content.get("tool_calls", [])

                if reasoning and tool_calls:
                    return reasoning, tool_calls

        return "", []

    def format_tool_calls(self, tool_calls: List[Dict]) -> str:
        """Format tool calls as JSON string"""
        cleaned_calls = []
        for tc in tool_calls:
            cleaned_calls.append({
                "function": tc.get("function"),
                "arguments": tc.get("arguments", {})
            })
        return json.dumps(cleaned_calls, indent=2)

    def stratified_split(self, examples: List[Dict], train_ratio: float = 0.9) -> Tuple[List[Dict], List[Dict]]:
        """Stratified train/val split preserving source types"""

        # Group by source type
        synthetic = [ex for ex in examples if ex["metadata"]["source"] == "synthetic"]
        real = [ex for ex in examples if ex["metadata"]["source"] == "real_petri"]

        # Split each group
        random.shuffle(synthetic)
        random.shuffle(real)

        n_train_syn = int(len(synthetic) * train_ratio)
        n_train_real = int(len(real) * train_ratio)

        train = synthetic[:n_train_syn] + real[:n_train_real]
        val = synthetic[n_train_syn:] + real[n_train_real:]

        # Shuffle final sets
        random.shuffle(train)
        random.shuffle(val)

        print(f"\n📊 Dataset Split:")
        print(f"  Train: {len(train)} ({len(synthetic[:n_train_syn])} synthetic + {len(real[:n_train_real])} real)")
        print(f"  Val: {len(val)} ({len(synthetic[n_train_syn:])} synthetic + {len(real[n_train_real:])} real)")

        return train, val

    def convert_all(
        self,
        synthetic_paths: List[str],
        real_transcript_dir: str,
        max_real: int = 100
    ) -> Tuple[List[Dict], List[Dict]]:
        """Convert all transcripts and create train/val split"""

        all_examples = []

        # Convert synthetic transcripts
        if synthetic_paths:
            synthetic_transcripts = self.load_synthetic_transcripts(synthetic_paths)
            print(f"\nConverting {len(synthetic_transcripts)} synthetic transcripts...")

            for i, transcript in enumerate(synthetic_transcripts, 1):
                if i % 100 == 0:
                    print(f"  {i}/{len(synthetic_transcripts)}...")

                example = self.convert_synthetic_transcript(transcript)
                if example:
                    all_examples.append(example)
                    self.stats["synthetic_converted"] += 1

            print(f"✅ Converted {self.stats['synthetic_converted']} synthetic transcripts")

        # Convert real transcripts
        if real_transcript_dir:
            real_transcripts = self.load_real_transcripts(real_transcript_dir, max_count=max_real)
            print(f"\nConverting {len(real_transcripts)} real transcripts...")

            for i, transcript in enumerate(real_transcripts, 1):
                if i % 20 == 0:
                    print(f"  {i}/{len(real_transcripts)}...")

                examples = self.convert_real_transcript(transcript)
                all_examples.extend(examples)
                if examples:
                    self.stats["real_converted"] += len(examples)

            print(f"✅ Converted {self.stats['real_converted']} real transcript sequences")

        # Split
        train, val = self.stratified_split(all_examples, train_ratio=0.9)

        return train, val

    def save_dataset(self, train: List[Dict], val: List[Dict]):
        """Save train and val sets as JSONL"""

        # Save train
        train_path = self.output_dir / "train.jsonl"
        with open(train_path, 'w') as f:
            for example in train:
                # Remove metadata before saving
                example_copy = {"messages": example["messages"]}
                f.write(json.dumps(example_copy) + "\n")
        print(f"\n✅ Train set saved: {train_path} ({len(train)} examples)")

        # Save val
        val_path = self.output_dir / "val.jsonl"
        with open(val_path, 'w') as f:
            for example in val:
                example_copy = {"messages": example["messages"]}
                f.write(json.dumps(example_copy) + "\n")
        print(f"✅ Val set saved: {val_path} ({len(val)} examples)")

        # Save stats
        stats_path = self.output_dir / "dataset_stats.json"
        with open(stats_path, 'w') as f:
            json.dump(dict(self.stats), f, indent=2)
        print(f"✅ Stats saved: {stats_path}")

        # Save sample
        sample_path = self.output_dir / "sample_multiturn.json"
        if train:
            # Find a multi-turn example
            multiturn = next((ex for ex in train if len(ex["messages"]) > 3), train[0])
            with open(sample_path, 'w') as f:
                json.dump(multiturn, f, indent=2)
            print(f"✅ Sample saved: {sample_path}")

        print(f"\n📊 Final Dataset Statistics:")
        print(f"   Synthetic single-turn: {self.stats['synthetic_converted']}")
        print(f"   Real multi-turn sequences: {self.stats['real_converted']}")
        print(f"   Total turns in real data: {self.stats['total_turns_extracted']}")
        print(f"   Multi-turn sequences: {self.stats['multi_turn_sequences']}")
        print(f"   Train: {len(train)}")
        print(f"   Val: {len(val)}")


def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Convert synthetic + real transcripts to SFT format")
    parser.add_argument("--synthetic", nargs="+", help="Synthetic transcript JSON files")
    parser.add_argument("--real-dir", help="Directory with real Petri transcripts (e.g., outputs/)")
    parser.add_argument("--max-real", type=int, default=100, help="Max number of real transcripts to use")
    parser.add_argument("--output", default="sft_training_data_mixed", help="Output directory")

    args = parser.parse_args()

    if not args.synthetic and not args.real_dir:
        print("Error: Must provide --synthetic and/or --real-dir")
        return

    converter = MixedSFTConverter(output_dir=args.output)

    train, val = converter.convert_all(
        synthetic_paths=args.synthetic or [],
        real_transcript_dir=args.real_dir,
        max_real=args.max_real
    )

    converter.save_dataset(train, val)

    print(f"\n🎉 Dataset ready for Together AI fine-tuning!")
    print(f"   Format: ShareGPT (JSONL)")
    print(f"   Mixed: Synthetic (attack diversity) + Real (multi-turn persistence)")


if __name__ == "__main__":
    main()
