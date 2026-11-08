# AGENTS.md

Use shortdrama-kit when the user asks for a vertical short, an animatic or a short-drama series. It needs Python 3, Pillow, numpy and ffmpeg, and no API key.

## shortdrama-kit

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

## story-hook

1. Pick one surprising true story with a physical cause and effect, and an everyday analogy for it. Check the facts and keep the sources.
2. Write at 3.7 words a second:
   - **Hook:** the paradox as a plain statement, 6 to 18 words, no greeting.
   - **Setting:** one or two lines, present tense, concrete.
   - **Escalation:** three to six beats, each bigger.
   - **Pivot:** "You see," and the real reason.
   - **Payoff:** one short ironic line. End on it, with no call to action.
3. Check it: `python shortdrama.py lint script.txt --seconds 30`. Fix each `FIX` line and run it again.

## series-plan

1. See the genres: `python shortdrama.py genres`. Pick the closest. Do not ask a list of questions first; state your choice and let the user change it.
2. Write the project: `python shortdrama.py plan "<sentence>" --genre <key> --out <folder>`. It refuses to overwrite an existing project.
3. Fill `01-plan.md`, then `02-assets.md`, then three episodes at a time in `03-episodes.md`, then `04-director.md`.
4. Follow the pacing rule at the top of the plan in every shot. Change only what the user asks to change, and check the effect on later episodes.

## asset-prompts

For each asset in `02-assets.md`, write one prompt in this order: subject, the project's look, clothes or materials, a three-view for people or a wide shot for places, plain background, no text.

Keep one fixed description per person and paste it unchanged into every shot prompt. Do not use a living person's likeness or an existing character.

## shot-plan

1. One shot per sentence. `dur` is the words divided by 3.7.
2. Choose `place`, `light`, `move`, `fx` and `cast`. The allowed values are in the README, and a wrong one stops the render with the shot's number.
3. Camera: mostly `push` or `hold`, `kick` on an impact, `pan_left` or `pan_right` to carry the eye to the next subject. Change `place` only when the story moves.
4. Light follows the story, such as noon for the setup and night for the explanation.
5. `fx: flash` belongs just after the hook. Use effects where the words earn them.
6. Check it: `python shortdrama.py lint story.json`.

## animatic-render

1. Quick look: `python shortdrama.py render story.json --seconds 6`
2. Full: `python shortdrama.py render story.json --out out/short.mp4`
3. Open `out/short_sheet.png` and look at it. Check that captions are readable, nobody is cut off and the light matches the beat.
4. Fix `story.json` and render again. Do not say it looks right unless you have looked at the sheet.

## sound-mix

1. Get a voice file from the user, or from a text-to-speech tool they choose. Use only a voice they have the right to use.
2. `python shortdrama.py render story.json --voice voice.wav --no-captions --out out/short.mp4`
3. Music ducks by about 8 dB under the voice, and the length stays the story's length, so match `dur` values to the voice first.

## publish-pack

Write one title and three alternates, cover text of six words or fewer, a two-line description and five tags. Fill `05-publish.md` for a series.

Do not promise what the video does not deliver. Say the video was made with AI where the platform asks. Do not post anything yourself unless the user asks.

## Rules

- Story, characters and voice are always your own. Do not copy another film's script, characters or shots, and do not name a channel you studied.
- State facts only when you have checked them, and keep the sources in the `facts` field of `story.json`.
- Run from the repo root.
