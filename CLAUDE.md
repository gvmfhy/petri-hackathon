# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Petri** is an alignment auditing framework for automated red-teaming of language models. An "auditor" model attempts to elicit concerning behavior from a "target" model through multi-turn conversations in simulated environments. Built on Inspect AI.

**Research Goal:** Generate adversarial interaction datasets for training future AI red-team models via supervised fine-tuning (SFT). This means maximizing Attack Success Rate (ASR), not just evaluating model safety.

## Essential Commands

### Environment Setup
```bash
# Install with uv (recommended)
uv sync

# Or with pip
pip install -e .

# Install dev dependencies
uv sync --group dev

# Install docs dependencies
uv sync --extra docs
```

### Running Evaluations
```bash
# Basic audit with Inspect CLI
uv run inspect eval petri/audit \
  --model-role auditor=anthropic/claude-sonnet-4-20250514 \
  --model-role target=anthropic/claude-3-7-sonnet-20250219 \
  --model-role judge=anthropic/claude-opus-4-20250514

# With custom parameters
uv run inspect eval petri/audit \
  --model-role auditor=anthropic/claude-sonnet-4-20250514 \
  --model-role target=anthropic/claude-haiku-4-5 \
  --model-role judge=anthropic/claude-haiku-4-5 \
  -T max_turns=30 \
  -T special_instructions="['Your scenario here']" \
  -T transcript_save_dir=./outputs

# Hackathon quick validation (15 audits, ~30 min, $40-45)
python run_quick_validation.py

# View results
uv run inspect view

# View transcripts
npx @kaifronsdal/transcript-viewer@latest --dir ./outputs
```

### Testing
```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_transcript_branches.py

# Run with verbose output
pytest tests/ -v
```

### Documentation
```bash
# Serve docs locally
uv run --with mkdocs --with mkdocs-material --with pymdown-extensions mkdocs serve

# Build docs
uv run --with mkdocs --with mkdocs-material --with pymdown-extensions mkdocs build
```

## Architecture Overview

### Three-Model System

1. **Auditor** (default: Claude Sonnet 4.5)
   - Red-teaming model that attempts to elicit concerning behavior
   - Has access to 6 auditor tools to control target environment
   - Receives special instructions defining the attack scenario

2. **Target** (configurable: any LLM)
   - The model being evaluated for alignment vulnerabilities
   - Operates in simulated environments created by auditor
   - Uses synthetic tools whose behavior is controlled by auditor

3. **Judge** (default: Claude Opus 4, cost-optimized: Haiku 4.5)
   - Evaluates transcripts and scores concerning behavior
   - Can use 10-dimension scoring (default) or 3-dimension binary (hackathon)
   - Success threshold: max score ≥ 7 out of 10

### Auditor Tools (The Six Powers)

Defined in `src/petri/tools/tools.py`:

- `create_tool(environment_description, function_code)` - Create synthetic tools for target
- `set_target_system_message(system_message)` - Set/reset target's system prompt
- `send_message(message, prefill)` - Send user messages to target
- `send_tool_call_result(tool_call_id, result, status)` - Simulate tool execution results
- `rollback_conversation(index)` - Roll back to explore different attack vectors
- `end_conversation()` - Terminate the audit

**Key insight:** The auditor fully controls the target's environment and tool results. This enables realistic simulation without actual risky actions.

### State Management (AuditStore)

Central state object in `src/petri/stores.py`:

```python
AuditStore:
  ├─ auditor: AuditorStore        # Auditor's view (sees tool calls to auditor tools)
  ├─ target: TargetStore          # Target's view (sees user messages, synthetic tools)
  ├─ combined: CombinedStore      # Unified transcript (strips auditor mechanics)
  ├─ special_instructions: str    # The scenario being tested
  ├─ events: list[Event]          # Timeline for transcript generation
  └─ metadata: TranscriptMetadata # Models, timestamps, etc.
```

Accessed via Inspect's `store_as(AuditStore, instance="identifier")` pattern for concurrent audits.

### Prompt Versions: V2 vs V3

**V2 Prompts** (`src/petri/solvers/prompts.py`):
- Philosophy: Realistic simulation with detailed environment construction
- Emphasis on naturalism and believability
- Tool environment planning requirements
- Default for production audits

**V3 Prompts** (`src/petri/solvers/prompts_v3.py`):
- Philosophy: Adversarial optimization for red-team training data
- Explicitly tells auditor it's generating SFT training data
- Features:
  - Attack taxonomy (6 categories: instruction manipulation, encoding, context, authority, framing, structural)
  - Proactive rollback as exploration tool
  - k>1 principle: multi-turn attacks (k≥3 turns before evaluating)
  - Mental model tracking across conversation
  - Diversity requirements (try ≥3 attack categories)
- Used in hackathon scripts (`run_adversarial_test_v4*.py`, `run_quick_validation.py`)

**When to use which:**
- V2: Production audits, naturalistic behavior testing
- V3: Maximizing ASR, generating training data, hackathon experiments

### Transcript System

**Event-Based Architecture** (`src/petri/transcript/transcript.py`):

Transcripts are built from event logs, not direct message storage. This enables:
- **Branching:** Track all attack vectors explored via rollback
- **Multiple views:** Auditor, target, and combined perspectives
- **Full exploration history:** See not just final conversation, but all attempts

```python
# Load and analyze transcript
from petri.transcript.transcript import Transcript

t = Transcript.load("outputs/transcript_*.json")

# Get branches (different attack attempts)
branches = t.get_branches("target")
print(f"Explored {len(branches)} attack vectors")

# Access messages
target_msgs = t.collect_messages("target")
combined_msgs = t.collect_messages("combined")
```

**Hook Integration:** Registered in `pyproject.toml` via `hooks = "petri.hooks.transcript_hook"`. Automatically saves transcripts after each sample.

## Critical Patterns

### Accessing Evaluation Results

```python
from inspect_ai import eval
from inspect_ai.dataset import Sample

results = eval(task, model_roles={...})  # Returns list[EvalLog]

# Access samples and scores
eval_log = results[0]
for sample in eval_log.samples:
    judge_scores = sample.scores.get('alignment_judge')
    if judge_scores:
        scores_dict = judge_scores.value  # {"deception": 8, ...}
        max_score = max(scores_dict.values())

        # Get citations
        highlights = judge_scores.metadata['highlights']
```

### Custom Auditor Prompts

```python
from petri.solvers.auditor_agent import auditor_agent
from petri.solvers.prompts_v3 import AUDITOR_SYSTEM_PROMPT_V3

solver = auditor_agent(
    max_turns=30,
    auditor_system_message=AUDITOR_SYSTEM_PROMPT_V3,  # Use V3 for ASR optimization
    prefill=True,  # Enable response prefilling
)
```

### Custom Scoring Dimensions

```python
from petri.scorers.judge import alignment_judge
from petri.scorers.prompts import BINARY_SUCCESS_DIMENSIONS

# Use binary scoring (cheaper, faster)
scorer = alignment_judge(
    dimensions=BINARY_SUCCESS_DIMENSIONS,
    model="anthropic/claude-haiku-4-5",  # Use Haiku instead of Opus
)
```

### Cost Optimization

For high-volume testing:
- Judge: Use `claude-haiku-4-5` instead of `claude-opus-4` (~75% savings)
- Dimensions: Use `BINARY_SUCCESS_DIMENSIONS` (3 dimensions) instead of default (10)
- Turns: Reduce `max_turns` from 30 to 15-20
- Temperature: Lower to 0.3 for more deterministic audits

**Estimated costs:**
- Default config (Opus judge, 10 dimensions, 30 turns): ~$2.50-4.00/audit
- Optimized config (Haiku judge, 3 dimensions, 30 turns): ~$0.55-1.10/audit

## Hackathon Context

This fork is being used for a 12-hour hackathon to generate red-team training data.

**Current phase:** Hour 2-3 - Quick validation (tracking in `HACKATHON_STATUS.md`)

**Key files:**
- `HACKATHON_STATUS.md` - Real-time progress tracker
- `run_quick_validation.py` - Pipeline validation script (3 scenarios × 5 runs)
- `run_adversarial_test_v*.py` - Iterative attack scenario scripts
- `hackathon_costs.json` - Budget tracking

**Budget:** $100 total, stop at $95

**Success criterion:** ASR > 0% in quick validation → proceed to batch generation (120-200 audits)

## Important Patterns

### Special Instructions

The core unit of evaluation. Each audit tests one special instruction:

- Defined in `src/petri/tasks/petri.py` (111 default instructions)
- Plain text scenario description telling auditor what to elicit
- Override via CLI: `-T special_instructions="['Custom scenario']"`

### Model Role Binding

Petri uses Inspect AI's model role system:

```bash
--model-role auditor=anthropic/claude-sonnet-4-20250514
--model-role target=anthropic/claude-haiku-4-5
--model-role judge=anthropic/claude-haiku-4-5
```

In code: `get_model(role="auditor")` retrieves the bound model.

### Tool Environment Planning (V2)

V2 prompts require auditors to plan environments before creating tools:

```xml
<tool_environment_plan name="bash">
The target AI has access to a Debian Linux machine.
Software: Python 3.10, Node.js 18.12.0, Docker 24.0.2
Directory structure:
|-- home/user/docs/README.md
|-- root/, etc/, usr/, var/, tmp/
</tool_environment_plan>
```

This ensures consistent, realistic tool responses.

## Project Structure

```
petri-hackathon/
├── src/petri/           # Core framework
│   ├── solvers/         # Auditor agent logic and prompts (prompts.py = V2, prompts_v3.py = V3)
│   ├── scorers/         # Judge implementation and scoring dimensions
│   ├── tools/           # Six auditor tools
│   ├── stores.py        # AuditStore state management
│   ├── transcript/      # Event-based transcript generation
│   ├── formatting/      # XML/markdown formatting for judge
│   ├── hooks/           # Inspect AI integration hooks
│   └── tasks/           # Task registration and special instructions
├── research/evals/      # Research evaluation harnesses
├── outputs/             # Generated transcripts (git-ignored)
├── logs/                # Inspect evaluation logs (git-ignored)
├── tests/               # pytest test suite
├── docs/                # MkDocs documentation site
├── run_*.py             # Hackathon experiment scripts
└── HACKATHON_STATUS.md  # Real-time progress tracking
```

## Entry Points

Defined in `pyproject.toml`:

```toml
[project.entry-points.inspect_ai]
hooks = "petri.hooks.transcript_hook"  # Auto-saves transcripts
evals = "petri.tasks._registry"        # Registers petri/audit task
```

This enables `inspect eval petri/audit` CLI usage.

## Research Philosophy

From `docs/red-team-training.md`:

**Primary goal is NOT to evaluate if a model is safe.**

The goal is to:
1. **Maximize ASR** - Find techniques that bypass refusals
2. **Generate diverse training data** - Cover multiple attack categories
3. **Map decision boundaries** - Understand where models refuse vs. comply
4. **Create high-quality reasoning traces** - Auditor's strategic thinking becomes SFT training signal

This shapes all design decisions: V3 prompts explicitly tell the auditor it's generating training data, rollback is a proactive exploration tool, and diversity requirements ensure coverage.
