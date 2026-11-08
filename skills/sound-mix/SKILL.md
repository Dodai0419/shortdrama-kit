---
name: sound-mix
description: Mix a voice recording over the short's music with ducking. Use when the user has a voice-over.
---

# sound-mix

1. Get a voice file from the user, or from a text-to-speech tool they choose. Use only a voice they have the right to use.
2. `python shortdrama.py render story.json --voice voice.wav --no-captions --out out/short.mp4`
3. Music ducks by about 8 dB under the voice, and the length stays the story's length, so match `dur` values to the voice first.

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
