---
name: animatic-render
description: Render story.json to an MP4 and a contact sheet, then check the result. Use when the user wants to see a short.
---

# animatic-render

1. Quick look: `python shortdrama.py render story.json --seconds 6`
2. Full: `python shortdrama.py render story.json --out out/short.mp4`
3. Open `out/short_sheet.png` and look at it. Check that captions are readable, nobody is cut off and the light matches the beat.
4. Fix `story.json` and render again. Do not say it looks right unless you have looked at the sheet.

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
