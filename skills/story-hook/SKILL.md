---
name: story-hook
description: Write a short-video script that holds people from the first second. Use when the user wants a script for a short or asks for a better hook.
---

# story-hook

1. Pick one surprising true story with a physical cause and effect, and an everyday analogy for it. Check the facts and keep the sources.
2. Write at 3.7 words a second:
   - **Hook:** the paradox as a plain statement, 6 to 18 words, no greeting.
   - **Setting:** one or two lines, present tense, concrete.
   - **Escalation:** three to six beats, each bigger.
   - **Pivot:** "You see," and the real reason.
   - **Payoff:** one short ironic line. End on it, with no call to action.
3. Check it: `python shortdrama.py lint script.txt --seconds 30`. Fix each `FIX` line and run it again.

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
