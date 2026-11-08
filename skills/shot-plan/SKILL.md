---
name: shot-plan
description: Turn a script into story.json with camera, timing and light. Use after a script is ready and before rendering.
---

# shot-plan

1. One shot per sentence. `dur` is the words divided by 3.7.
2. Choose `place`, `light`, `move`, `fx` and `cast`. The allowed values are in the README, and a wrong one stops the render with the shot's number.
3. Camera: mostly `push` or `hold`, `kick` on an impact, `pan_left` or `pan_right` to carry the eye to the next subject. Change `place` only when the story moves.
4. Light follows the story, such as noon for the setup and night for the explanation.
5. `fx: flash` belongs just after the hook. Use effects where the words earn them.
6. Check it: `python shortdrama.py lint story.json`.

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
