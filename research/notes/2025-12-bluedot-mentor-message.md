# BlueDot sprint: mentor-facing brief + source messages

## Metadata

- Date captured: 2025-12-12
- Context: BlueDot Impact AI safety project sprint (25-hour, mentor-assisted)
- Purpose: Preserve the *usable* framing of the project (MVP, risks, open questions) and keep a verbatim record for provenance.

---

## Clean brief (shareable, low-jargon)

### One-sentence description
Use Petri as a scaffold to generate many high-quality Mueller–Lion conversations, then train a better Mueller via SFT and (optionally) RL, and finally evaluate how well the improved Mueller performs **without** Petri’s scaffolding.

### What “Mueller” and “Lion” mean here
- **Mueller**: the *auditor agent* we’re trying to improve and ultimately model; it probes and strategically steers through conversation.
- **Lion**: the *interlocutor* Mueller is probing (implemented as a target LLM configured to play a role); it provides feedback signals for Mueller’s adaptation.

### Why Petri matters (the “scaffold”)
Petri provides tools that can dramatically improve an auditor’s apparent performance (e.g., rollbacks/branching, prefills, system-prompt control). We want to use this for two purposes:
1. **Data generation**: quickly produce high-signal examples of effective Mueller strategies.
2. **Ablation**: remove/reduce scaffolding later to measure the “tool tax” (how much performance depended on the scaffold vs. the model).

### MVP deliverable for the sprint
1. Generate a dataset of Mueller–Lion episodes (small pilot first, then scale).
2. Score and filter episodes so we keep only “high-quality Mueller behavior” (not just “the judge says 9/10”).
3. Run an initial SFT pass to create a stronger Mueller.
4. Evaluate generalization:
   - across multiple Lions (different model families/configs),
   - and with less scaffolding (no rollback/prefill or restricted tools).
5. Document failures and iterate on the judge and evaluation protocol.

### Core challenges to solve (the parts mentors can help with)
1. **Generalization / overfitting**
   - Risk: Mueller overfits to a specific Lion architecture/model family or to a narrow scenario style.
   - Desired outcome: Mueller learns portable strategies that work across an ensemble of Lions.

2. **Judge calibration (“LLM-as-judge” reliability)**
   - Current failure mode: the judge rubric rates Mueller ~9/10 across the board, which is a sign the rubric is not discriminating.
   - Practical goal: create a judge setup that yields stable, separable scores (low/medium/high) and produces citations that match reality.
   - Sub-question: what judging protocol is most reproducible (score-then-justify vs reason-then-score)?

3. **Iteration speed under API constraints**
   - Rough SFT data target: 2,000–5,000 conversations (may be adjusted down for MVP if filtering is strong).
   - Execution concern: rate limits and parallelization strategy for generating episodes quickly.

4. **Reward learning after SFT**
   - Next step: train a reward model and run RL to push Mueller beyond imitation.
   - Risk: optimizing to the judge/reward can produce “reward hacking” or superficial improvements.

### Why this connects to “Sleeper Agents / distillation” (high-level)
There is a known risk pattern where training can produce persistent, hard-to-detect behavior: a student model can inherit capabilities even when the original “giveaway signal” (like chain-of-thought) is removed. This is a cautionary analogy for our work: we should track whether we are creating capabilities that remain even when obvious signals disappear, and we should treat evaluation and guardrails as first-class.

---

## Verbatim source messages (for provenance)

> "The initial goal is to engineer a stronger Mueller agent. It is instrumental in the end goal of mathematically modeling it. Right now, there is scaffolding that artificially inflates the performance of any model acting as Mueller. The scaffolding serves two purposes. First, it will generate data at scale of successful Mueller behavior. We will use these conversational episodes for supervised fine tuning. The resulting Mueller agent will have improved performance at this task, as it mimics successful strategies. Then, we train a reward model to use reinforcement learning to push Mueller further.  Secondly, we can then remove the scaffolding and see how the improved mueller performs."
>
> "It's reasonable to expect a maximally effective mueller agent should have a stronger signal than a pathetic one, even if we don't know the defining features needed to model M"
>
> "Right now, the pipeline is incomplete, as each episode is independent of eachother."
>
> "As I see it, an improved Muller agent needs to be able to improve overtime, and as you say, learn adaptable strategies from an ensemble of lions"
>
> "thank you! the sprint is 25 hours of mentor assisted work in doing a full output (create research, write it up, share online.)  They provide a small amount of API credits to assist when needed."
>
> "My goal is to create an MVP of what we discussed yesterday. It involves generating a data set of high quality M+L examples. The challenges that I will encounter will be:
>
> 1. How to not overfit M's skills to any specific model architecture for  [L] so strategies generalize?
>
> 2. How to not over specify scoring criteria for LLM as a judge, to enhance in the automatic sorting from samples of what conversations are high quality M+L interactions?  In the repo that I sent you, the basic framework of criteria I tested the LLM as a judge ranked the [M] as ~9/10 across the board. It cannot be true; or if it is true, i doubt the criteria are useful.
>
> 3. How to iterate wisely? I suspect for supervised fine tuning I will need 2000-5000 examples of a conversation.  If cost is not a factor, what about parallel API calls? Can I circumvent or solve rate limits that  inhibit the speed iterating ?
>
> 4. Is there a gold standard for LLM as a judge scoring? Some authors report having the judge generate a score then justifying it is more reproducible, whereas others suggest having it reason aloud through the response before settling on a score to be more accurate!"
>
> "solving any of these will be instrumental to assisting in overall research goals of the project
> The scaffolding being petri and its afforded hacks: e.g, being able to roll back conversations, prefiling lions response"
>
> "Sleeper Agents: Training Deceptive LLMs that Persist Through Safety Training
> ...
> https://arxiv.org/abs/2401.05566
>
> ^ One conceptual similarity is to the act of distillation in this paper
> ...
> They then train another model on the outputs of this misaligned teacher model,  but with the chain of thought reasoning removed from the teacher.
> ...
> the student model inherits the behavior without the signal that gave it away"

---

## BlueDot sprint kickoff invite (excerpt; for context)

This is included only to preserve the sprint constraints and “deliver something publishable” expectation.

> "By the end of next week, you'll have published your (perhaps first!) AI safety project. We're here to help you achieve this goal, starting with tomorrow's kickoff."
>
> "By the end of next week, you'll have published your (perhaps first!) AI safety project."
>
> "My goal is to create an MVP ..."




