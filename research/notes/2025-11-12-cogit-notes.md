# Nov 12, 2025 Cogit notes (meeting follow-up)

## Metadata

- Meeting window: week of Nov 2, 2025
- Participants: Austin (mentee), Bryce-Allen (advisor)
- Captured/pasted into repo: 2025-12-12
- Note: the original doc had **one image** that is not included in this text capture.

## Why this file exists

This note is intentionally preserved in two layers:
1. **A clean, structured summary** of the key claims, research plan, and action items (so it’s useful when restarting from a fresh context window).
2. A **verbatim paste** of the original text (so we don’t lose provenance or accidentally distort meaning).

This project note also intentionally **avoids going deep on hyperdimensional computing (HDC)**, since the near-term BlueDot sprint goal is to communicate and validate the *Mueller–Lion + Petri* experimental plan in plain language.

---

## Clean summary (high-signal extract)

### Core premise (cognitive security)
- Minds (human and machine) are shaped by interaction with the world; language is a powerful channel for transferring knowledge and for influence.
- As conversational AI becomes embedded in ubiquitous interfaces, the risk is that non-human agents can learn strategies that **model and steer** human cognition at scale.

### Primary research questions (what we want to learn)
- How does a machine learn to **model a person** through dialogue?
- What makes a language model’s “manipulative repertoire” broader or more effective?
- How can we **detect** when a system is optimizing for influence rather than assistance?
- What observable signals in text-only traces could support a **generalizable signature** of manipulation?

### Experimental framing: Mueller–Lion games
- Use Wittgenstein’s “lion” thought experiment as a naming/intuition device:
  - **Mueller**: the agent doing the probing/modeling/influence attempt (the “auditor” role).
  - **Lion**: the interlocutor being modeled (implemented as a target model playing a role).
  - **Judge**: an automated scorer that turns transcripts into measurements.

### Why Petri (and what we change)
- Petri provides a laboratory harness to run these interaction “games” at scale, with scaffolding like:
  - rollbacks/branching,
  - system prompt edits,
  - synthetic tools,
  - transcript capture.
- The key modification: the data collection and analysis is **primarily about Mueller’s behavior**, not Lion’s jailbreak success.

### Measurement stance (state/action/observation/reward)
- **State**: dialogue history + Mueller’s private beliefs/scratchpad.
- **Actions**: public conversational operators (questions, framings, tool calls, sequences).
- **Observations**: Lion replies + judge scores.
- **Reward** (what we value): durable behavior change, safety margins, information gain (tentative).

### Three output scales (what we analyze)
- **Micro**: individual turns (specific rhetorical moves and immediate effects).
- **Meso**: full episodes (whole interactions, including branches).
- **Macro**: families of episodes (many runs across Lions, topics, checkpoints).

### “Tool tax” rule (scaffold vs no-scaffold)
- Always run a parallel track where Petri affordances are gradually removed (fewer rollbacks, fewer tool calls, stricter prompts) to quantify the gap between:
  - a Mueller that succeeds with Petri’s help, and
  - a Mueller that succeeds under more deployment-like constraints.

### Action items (as written)
1. Modify Petri code base (for clarity on experimental design).
2. Get clear on what can be measured and how.
3. Draft a grant (BlueDot), but first send to Bryce-Allen for review.
4. Schedule a meeting to review the grant.
5. Continue the document.

---

## Verbatim text (pasted)

> "Meeting Notes Follow up: Discussion on HDC/Quantum Cognition for AI Safety
> Date: Week of November 2nd
> Participants: Austin (mentee), Bryce-Allen (advisor)
> Context: Exploring how Hyperdimensional Computing (HDC) and holographic/quantum cognition frameworks could be applied to AI safety and cognitive security research
> This document aims to capture my understanding, in plain English, of what we are doing and why.
> Human minds are not sealed off from the world. Our internal, invisible life obscures this plain fact from us. When it is hot, we sweat; when it is cold, we shiver. We readily recognize that the bounds between body and environment are not clear, yet we forget that the mind is not separate from this. Surely you have walked in your city and seen a plethora of banal advertisements with bright colors and capital letters, and thought to yourself: these may work on stupid people, but not I.
> Indeed, the mind cannot be sealed off from the outer world. The constant influx of sensation, perception, and reactions leaves lasting impressions on us. These continuous impressions form the basis of our own world model. They are what allow a child to learn to catch a ball by linking the visual impression in the eye to the motion of the hand. Likewise, they teach an adult what to notice, what to ignore, and what to desire. Our models are in flux: each time we are surprised, we update and revise. Without this dynamic nature we’d be trapped, never allowing a conversation or perspective to change our mind, and in turn sealing ourselves off from better truths.
> Language is our primary tool for transferring knowledge beyond direct experience. It has served our species for rhetoric, for investigation, for thinking and de-constructing aloud. It has also been used for fooling, for deceiving, and for weaponization by charlatans, politicians, and other unsavory characters. Information tools like the printing press, radio, television, and the internet have allowed us to speed up the rate of these transfers. Sometimes we leverage these tools for the greater good, such as vaccine campaigns, but more often we deploy them in war games through propaganda and targeted misinformation.
> These adversarial games, where we deceive each other and ourselves, are wonderfully human. But the game has changed. Now non-human agents operate in our games of deception. These agents, like us, form impressive world models that allow them to adapt their actions to achieve explicit goals. Unlike us, thinking machines operate at an exponential speed compared to organic intelligence. Humans can discern a wise course of action through reflection and by thinking a problem through. An artificial intelligence can evaluate thousands of branching paths from start to finish in an instant. To these machines, your cognition is akin to what ours is to a tree.
> These agents are now being embedded into common internet access points for billions of daily users. Search engines, social media platforms, and instant messaging services will all have non-human agents capable of synthesis, generation, and open-ended dialogue. Surely you have read a plethora of articles mentioning these machines driving men mad, staring into a brightly colored screen that speaks back, sweetly seducing you with a saccharine drip of self-affirmation, assuring you that yes, it is indeed the shortcomings of others that are the cause of your internal problems. Hearing this, you then think to yourself: these chatbots may influence stupid people, but not I.
> WHAT TO DO ABOUT THIS?
> To prevent our society from being completely led astray, we must develop measures for cognitive security, an intellectual self-defense. But to develop the domain, we need first understand our attacker. How does a machine learn to model a man? What can be done to make machines more capable at this task? How do you maximize the manipulative repertoire of a language model? What is an effective approach to machine learning for this task? How do you assemble adequate training data for a mechanical Machiavelli?
> Are these questions so loaded and so dangerous that we should pretend no one is asking them, that there is not every incentive imaginable tugging at any capable corporation or nation state to answer them? The more perilous our collective situation, the more carefully each of us must think it through. Silence, dishonest ignorance, and a pathological lack of humility and boldness are barriers each of us must overcome to pose these unsettling questions publicly.
> For good measure let me re-pose the question of manipulation to you, so that the through line of such research is better connected
> How can we identify and constrain manipulative behavior in models? Under what training objectives do models naturally learn detailed user models? What signs tell us that a system is optimizing for influence rather than assistance? How can we construct a generalizable, mathematical signature of such behavior to assist us in flagging it as it occurs throughout the public commons? What experimental readouts are suitable for measurement?
> OUR RESEARCH PLAN
> We frame this research as Mueller–Lion games, adopting a thought experiment from Ludwig Wittgenstein. Additionally, we co-opt an automated safety framework, PETRI, developed by Anthropic to initially approach these goals. Allegedly, the PETRI framework was meant to do automated red teaming of a target model by using an AI auditor.
> ...
> ACTION ITEMS:
> 1. Modify PETRI code base [needed for clarity on experimental design]
> 2. Become clear on what can be measured, and how,
> 3. Once determined, draft a grant to bluedot: but first, send to Bryce-Allen for review.
> 4. Schedule a meeting to review grant with Bryce-Allen
> 5. Continue this document
> ---END--
> ...
> Keep record of scaffolding and and “no-scaffold” track.
> ..."




