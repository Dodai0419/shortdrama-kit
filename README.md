<div align="center">

# shortdrama-kit

**Turn one sentence into a vertical animated short: 8 skills, 21 genre templates, no API key.**

[Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts) needs Remotion and three.js. [AI Manju Skills](https://github.com/zhanghao123vip/ai-manju-skills) stops at the prompts. This goes from your sentence to an MP4 with one Python file and ffmpeg.

Works with **Claude Code** and **Codex**.

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg) ![Status: prototype](https://img.shields.io/badge/status-prototype-orange.svg)

![A 21-second vertical short about the Leaning Tower of Pisa](docs/tower.gif)

<sub>Real output of `python shortdrama.py demo`, 270 px wide and without sound here. [The MP4](docs/tower.mp4) is 540x960 with an original synthesized march. It has no voice-over: bring your own with `--voice`.</sub>

</div>

## Install in Claude Code or Codex

```bash
/plugin marketplace add Dodai0419/shortdrama-kit
/plugin install shortdrama-kit@shortdrama-kit
```

```bash
git clone https://github.com/Dodai0419/shortdrama-kit && cp -r shortdrama-kit/skills/* ~/.codex/skills/
```

Then ask: "Make a 30-second short about why the Titanic's lookouts had no binoculars."

## Quick start

You need Python 3 and ffmpeg.

```bash
git clone https://github.com/Dodai0419/shortdrama-kit && cd shortdrama-kit
pip install pillow numpy
python shortdrama.py demo
```

```text
out/tower.mp4: 21.7 s, 521 frames, 540x960, rendered in 37.7 s
sheet: out/tower_sheet.png
```

From your own sentence:

```bash
python shortdrama.py plan "A cook finds a sword in the rice" --genre wuxia --out my-drama
python shortdrama.py render my-drama/story.json
```

## What you get

### A short that moves

Twelve frames from the demo. Everything is drawn by the code: the painted town, ink lines, flat cartoon characters, the light changing from noon to sunset to night, and word-at-a-time captions.

![Contact sheet of the Pisa short](docs/sheet.png)

### From one sentence, in one command

This is the untouched `story.json` that `plan` writes for "A cook finds a sword in the rice". It is a skeleton for you or your agent to rewrite, and it already renders, so you see the timing at once.

![Contact sheet of the generated skeleton](docs/plan_sheet.png)

### A full production plan for a series

`plan` writes five documents, following the five stages of AI Manju Skills, with the numbers for your genre filled in:

| File | What goes in it |
|------|----------------|
| `01-plan.md` | Project card, defaults, the genre's pacing rule, and what to write next |
| `02-assets.md` | One image prompt per recurring person, prop, place and effect |
| `03-episodes.md` | Episode scripts, three at a time |
| `04-director.md` | Shot list with camera, line, image prompt, video prompt and sound |
| `05-publish.md` | Title, alternates, cover text, description and tags |
| `story.json` | A first animatic you can render now |

```text
# Martial arts: project card

**One sentence:** A cook finds a sword in the rice

| Default | Value (change anything) |
|---|---|
| Season | 30 episodes, about 4 minutes each |
| Each episode | 24-36 shots, 3-12 seconds per shot |
| Frame | 9:16 vertical, 1080x1920, 24 fps |
| Look | ink-wash anime, cinematic 2.5D |
| Audience | martial arts fans |

**Pace for this genre:** Mostly still. A standoff can run long on wind and eyes;
the strike is a few short shots and one move decides it.
```

### A script check before you render

The rules come from a study of 20 short videos, published with Claude Animated Shorts.

```bash
python shortdrama.py lint examples/tower/story.json
```

```text
ok  hook    first sentence is 15 words; state the paradox in 6-18 words with no greeting
ok  pivot   turn to the real reason with "You see,"
ok  ending  end on the twist: short last line, no call to action
ok  pace    3.5 words a second; the reference shorts run 3.5-4.1
```

It exits non-zero if anything needs fixing, so an agent can loop on it.

## The 8 skills

| Skill | Job |
|-------|-----|
| `shortdrama-kit` | Finds where you are and calls the right skill |
| `story-hook` | Picks a true surprising story, then writes it to the formula |
| `series-plan` | One sentence to a season plan in any of 21 genres |
| `asset-prompts` | A consistent image prompt for every person, prop and place |
| `shot-plan` | Turns a script into `story.json`, with camera and timing rules |
| `animatic-render` | Renders the MP4 and contact sheet, then checks the frames |
| `sound-mix` | Mixes a voice recording over the march, with ducking |
| `publish-pack` | Title, cover text, description and tags |

## The 21 genres

```bash
python shortdrama.py genres
```

| Key | Genre | Shots per episode | Seconds per shot |
|-----|-------|-------------------|-----------------|
| `chongsheng` | Rebirth revenge | 32-44 | 3-9 |
| `chuanyue` | Time-slip | 28-40 | 4-10 |
| `dushi` | City comeback | 38-54 | 3-8 |
| `gongdou` | Palace intrigue | 24-34 | 5-12 |
| `jiating` | Family drama | 22-32 | 5-14 |
| `minsu` | Folk horror | 22-30 | 5-14 |
| `moshi` | Wasteland survival | 34-46 | 3-9 |
| `niandai` | Period slice of life | 22-32 | 5-13 |
| `quanmou` | Court schemes | 22-32 | 5-12 |
| `shangzhan` | Business battle | 26-36 | 4-10 |
| `tianchong` | Sweet romance | 28-42 | 4-12 |
| `wuxia` | Martial arts | 24-36 | 3-12 |
| `xiaoyuan` | Campus youth | 22-30 | 5-13 |
| `xihuan` | Western fantasy | 30-42 | 3-10 |
| `xingji` | Space and mecha | 30-42 | 3-10 |
| `xitong` | Game-system rules | 32-44 | 3-9 |
| `xuanhuan` | Dark xianxia | 34-48 | 3-10 |
| `xuanyi` | Crime mystery | 24-36 | 4-12 |
| `yule` | Showbiz | 34-46 | 3-8 |
| `zhaidou` | Household schemes | 26-36 | 4-11 |
| `zhongtian` | Farming and trade | 24-34 | 4-12 |

Each one also carries its look, audience and a pacing rule, condensed into English from the source templates.

## Writing a story.json

```json
{
  "title": "The Tower That Was Saved by a War",
  "size": [540, 960],
  "fps": 24,
  "shots": [
    {
      "say": "They spent two hundred years building a tower that started falling over in year five.",
      "dur": 4.3,
      "place": "town",
      "light": "noon",
      "props": {"tower": 5},
      "move": "push",
      "fx": "flash",
      "cast": [{"who": "mason", "x": 0.26, "face": "shock"}]
    }
  ]
}
```

| Field | Choices |
|-------|---------|
| `place` | `town`, `field`, `night`, `room` |
| `light` | `noon`, `golden`, `night` |
| `move` | `hold`, `push`, `pull`, `pan_left`, `pan_right`, `kick` |
| `fx` | `flash`, `dust`, `stars`, `notes`, `shake` |
| `face` | `flat`, `happy`, `laugh`, `shock`, `worry` |
| `props` | `{"tower": degrees}`, the only prop so far |
| `who` | Any name. The same name always gets the same colors |

A wrong value stops the render and names the shot, so an agent can fix it alone.

## The rules it builds in

These are measured values from the Claude Animated Shorts study, applied in the code:

| Rule | How it shows up |
|------|----------------|
| Moves are ease-out bursts: fastest in the first frame, then settling | `ease_out` in every camera move |
| Hard cuts almost never; dissolve when the place changes | A 7-frame dissolve between places |
| A white flash after the hook | `fx: flash`, 4 frames |
| Soft depth behind the action | The far layer is blurred, and layers move at different speeds |
| Light changes with the story | Noon, golden hour and night recolor the world and the characters |
| Music sits 5 to 10 dB under the voice | `--voice` ducks the march by about 8 dB |
| Voice starts at once, with no intro or outro | The lint check fails greetings and sign-offs |

## The problem

- Animated-short skills give a great result, but they start with a Remotion project, three.js, Node and a 1.3 GB asset folder.
- Prompt packs give you a plan and then send you to a paid video generator before you have seen the timing.
- Most scripts lose people in the first three seconds, and nothing checks for that.

## The solution

| Idea | Fixes |
|------|-------|
| **Procedural 2.5D renderer** | A real MP4 from Python, with no paid API and no model download |
| **Five-stage plan in 21 genres** | One sentence becomes a production document with the right pacing numbers |
| **Script lint with measured rules** | Finds a weak hook or a wrong pace before the render |
| **See the timing first** | The animatic is free, so spend generator credits only on what works |
| **Original sound** | A synthesized march and effects, so nothing needs licensing |

## Why this instead of the sources

| | [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts) | [AI Manju Skills](https://github.com/zhanghao123vip/ai-manju-skills) | shortdrama-kit |
|---|---|---|---|
| Output | **Finished 3D-world film, 1440x2560** | Documents and prompts | Flat 2.5D animatic, 540x960 by default |
| Needs | Remotion, three.js, Node, Python, ffmpeg | A chat tool | Python, Pillow, numpy, ffmpeg |
| Real 3D world, lens blur, lighting per shot | **Yes** | No | **No**, parallax layers and a recolor |
| Worlds and props | **Any you model** | Prompts for any | **Four places and one prop** |
| Voice | **Timed word by word to your voice file** | Not applicable | Your file mixed in, not yet timed to words |
| Full prompts for 30 episodes | No | **Yes, about 300 lines per genre** | Condensed: the genre rules and five stages |
| Language | English | **Chinese** | English |
| Sentence to MP4 in one command | No | No | **Yes** |

Choose Claude Animated Shorts for a film you will publish. Choose AI Manju Skills for the most detailed series prompts, in Chinese. Choose this one to see a story move today, on any machine, for free.

## Benchmarks

| | Claude Animated Shorts | shortdrama-kit |
|---|---|---|
| Render of a 21.7 s, 540x960 short | not measured | 30-105 s wall, 30-43 s Python CPU |
| Render of the first 7.2 s | not measured | 15-17 s wall, 10.6-11.8 s Python CPU |
| Lines of code | 7,420 (`templates/`: TypeScript and Python) | 700 |
| Dependencies | Remotion, `@remotion/three`, Node, Python, ffmpeg | Pillow, numpy, ffmpeg |

```bash
python bench/bench.py 6
python bench/bench.py
```

Windows 11, Python 3.11, on a machine at about 100% CPU from other work, so expect faster on an idle one, and go by the CPU figure. Five runs across two sessions. Claude Animated Shorts needs a Remotion project and was not run here. The line counts and the pictures are not like for like: its result is far richer.

## Testing and limits

- 25 tests, including a real render checked with `ffprobe`, source values for the genres, script rules, sound length and clipping, and every place in every light.
- No voice generation. Record your own, or bring a file from any text-to-speech tool.
- Captions are on by default because the demo has no voice. Use `--no-captions` when you have one.
- Characters do not walk across the frame or act out specific props yet. They stand, bob, blink and change faces.
- The Pisa facts in the demo are listed in `examples/tower/story.json`.

```bash
python -m unittest discover -s tests -q
```

## Inspired by

- [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (MIT): the script formula, camera and picture rules from its study. Its reference frames are for style study only and are not included here. None of its code was copied.
- [zhanghao123vip/ai-manju-skills](https://github.com/zhanghao123vip/ai-manju-skills) (MIT): the 21 genres, their numbers and pacing, and the five stages, condensed into English.

## Roadmap

- [ ] Time actions and captions to a voice file's word timings
- [ ] More places, props and walking characters
- [ ] Send `04-director.md` prompts to a local image model

## License

MIT

For a transparent pixel-art sprite to use in your next scene, see [truepixel](https://github.com/Dodai0419/truepixel).
