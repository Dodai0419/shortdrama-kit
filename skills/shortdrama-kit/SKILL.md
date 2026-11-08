---
name: shortdrama-kit
description: Make a vertical animated short or a short-drama series from one sentence, offline and with no API key. Use when the user asks for a short, a reel, a shorts video, an animatic, or an AI manju or short drama.
---

# shortdrama-kit

Find where the user is, then use the next skill:

| They have | Next |
|---|---|
| A topic or nothing yet | `story-hook` for one short, `series-plan` for a series |
| A script | `shot-plan` |
| A `story.json` | `animatic-render` |
| A rendered short and a voice recording | `sound-mix` |
| A finished short | `publish-pack` |
| Characters to generate elsewhere | `asset-prompts` |

Try it first: `python shortdrama.py demo`

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
