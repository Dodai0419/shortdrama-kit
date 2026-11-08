---
name: series-plan
description: Plan a whole short-drama series from one sentence in any of 21 genres. Use when the user wants a series, a season or an AI manju plan.
---

# series-plan

1. See the genres: `python shortdrama.py genres`. Pick the closest. Do not ask a list of questions first; state your choice and let the user change it.
2. Write the project: `python shortdrama.py plan "<sentence>" --genre <key> --out <folder>`. It refuses to overwrite an existing project.
3. Fill `01-plan.md`, then `02-assets.md`, then three episodes at a time in `03-episodes.md`, then `04-director.md`.
4. Follow the pacing rule at the top of the plan in every shot. Change only what the user asks to change, and check the effect on later episodes.

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
