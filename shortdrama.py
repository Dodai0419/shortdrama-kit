#!/usr/bin/env python3
"""shortdrama-kit: turn one sentence into a vertical animated short, offline, with no API key.

The 21 genre rules and the five production stages come from zhanghao123vip/ai-manju-skills (MIT).
The script formula, camera rules and picture rules come from mromidev/claude-animated-shorts (MIT).
Needs Pillow, numpy and ffmpeg.
"""
import argparse, json, math, random, re, shutil, subprocess, sys, time, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
RATE = 44100

# ---------- 21 genres: (name, style, shots per 4-minute episode, seconds per shot, audience, pace) ----------
_G = {
    "chongsheng": ("Rebirth revenge", "modern realist anime, cinematic 2.5D", (32, 44), (3, 9), "revenge fans", "This life fast, past life slow. Flashbacks sit in long heavy shots; each comeback is one line, then one reaction."),
    "chuanyue": ("Time-slip", "period anime, cinematic 2.5D", (28, 40), (4, 10), "underdog heroine fans", "Drop the lead into trouble at once. Jokes run on short shot-and-reaction pairs; slow down when a problem gets solved so people see how."),
    "dushi": ("City comeback", "modern realist anime, cinematic 2.5D", (38, 54), (3, 8), "power fantasy fans", "Fast. Humiliation builds, and the payback is quick cuts between hero, rival and crowd. Never linger on the win."),
    "gongdou": ("Palace intrigue", "period anime, cinematic 2.5D", (24, 34), (5, 12), "strong heroine fans", "A slow knife. Leave a look and a pause after every line; greetings can be long shots. Cut fast only when masks drop."),
    "jiating": ("Family drama", "live-action realist film look", (22, 32), (5, 14), "family drama fans", "Like real life. Dinner and arguments play in long shots without tricks; go close only when it erupts."),
    "minsu": ("Folk horror", "dark folk anime, cinematic 2.5D", (22, 30), (5, 14), "mystery and horror fans", "Slow pressure. Long shots let people notice what is wrong; then one sudden short shot. No rapid-fire scares."),
    "moshi": ("Wasteland survival", "gritty wasteland anime, cinematic 2.5D", (34, 46), (3, 9), "survival fans", "Never fully relax. Escapes run on short cuts; counting supplies can slow down so people breathe."),
    "niandai": ("Period slice of life", "film-grain period anime, cinematic 2.5D", (22, 32), (5, 13), "nostalgia fans", "Unhurried. Give objects and daily life time; speed up only in arguments. Do not chop up the warm scenes."),
    "quanmou": ("Court schemes", "weighty period anime, cinematic 2.5D", (22, 32), (5, 12), "strategy fans", "Heavy. Court standoffs use long shots and subtext; speed up when the trap closes."),
    "shangzhan": ("Business battle", "modern realist anime, cinematic 2.5D", (26, 36), (4, 10), "workplace drama fans", "Watch the exchange. Talks run at speaking pace; slow before the reveal, then cut to the rival's face."),
    "tianchong": ("Sweet romance", "polished modern anime, cinematic 2.5D", (28, 42), (4, 12), "romance fans", "Leave room to breathe. Drawing close and eye contact get long slow shots; everyday teasing can be light."),
    "wuxia": ("Martial arts", "ink-wash anime, cinematic 2.5D", (24, 36), (3, 12), "martial arts fans", "Mostly still. A standoff can run long on wind and eyes; the strike is a few short shots and one move decides it."),
    "xiaoyuan": ("Campus youth", "fresh light anime, cinematic 2.5D", (22, 30), (5, 13), "young romance fans", "Gentle. Use setting and empty space; wind, light and walking can each be a shot. Silence beats dialogue."),
    "xihuan": ("Western fantasy", "painted fantasy anime, cinematic 2.5D", (30, 42), (3, 10), "fantasy fans", "Balls and academies stretch out, duels get a long fuse, spells are short shots, and big scenes get a long look."),
    "xingji": ("Space and mecha", "hard sci-fi CG anime, cinematic 2.5D", (30, 42), (3, 10), "sci-fi fans", "Slow inside, fast outside. Cockpits belong to the people; mecha and fleets get short shots with real weight."),
    "xitong": ("Game-system rules", "cinematic 2.5D anime that changes with each stage", (32, 44), (3, 9), "level-clearing fans", "Follow the rules. Slow on puzzles so clues read, fast on countdowns; the real world moves slower than the stages."),
    "xuanhuan": ("Dark xianxia", "dark eastern fantasy anime, cinematic 2.5D", (34, 48), (3, 10), "action fantasy fans", "Steady talk, shattered fights. Standoffs hold; exchanges cut in 3 to 5 second shots; leave one still beat before the big move."),
    "xuanyi": ("Crime mystery", "cold realist anime, cinematic 2.5D", (24, 36), (4, 12), "mystery fans", "Tight and loose in turns. Slow on searches so clues read, tighten on reversals, short shots only for chases."),
    "yule": ("Showbiz", "polished modern anime, cinematic 2.5D", (34, 46), (3, 8), "showbiz drama fans", "Fast gossip, long stage. Trending posts and backstage cut quickly; give the big performance a full long shot."),
    "zhaidou": ("Household schemes", "period anime, cinematic 2.5D", (26, 36), (4, 11), "strong heroine fans", "A slow simmer. Lines go back and forth, tighten when proof appears, and the rival walks into the pit step by step."),
    "zhongtian": ("Farming and trade", "warm period anime, cinematic 2.5D", (24, 34), (4, 12), "cozy story fans", "Healing. Cooking and craft run in long unbroken shots; sums and squabbles stay light and funny."),
}
GENRES = {k: dict(zip(("name", "style", "shots", "seconds", "audience", "pace"), v)) for k, v in _G.items()}

PLACES = ("town", "field", "night", "room")
LIGHTS = {  # sky top, sky bottom, tint over the world, ambient
    "noon": ((92, 170, 235), (214, 236, 245), (255, 250, 240)),
    "golden": ((236, 128, 86), (252, 214, 140), (255, 214, 170)),
    "night": ((22, 28, 74), (64, 58, 122), (128, 142, 214)),
}
MOVES = ("hold", "push", "pull", "pan_left", "pan_right", "kick")
FX = ("", "flash", "dust", "stars", "notes", "shake")
FACES = ("flat", "happy", "laugh", "shock", "worry")
PALETTE = [((226, 72, 66), (250, 214, 176)), ((52, 112, 196), (240, 196, 150)), ((58, 150, 96), (198, 142, 100)), ((236, 170, 50), (244, 208, 170)), ((142, 84, 176), (168, 112, 80))]


# ---------- stage 1-5: plan ----------
def _shot(say, dur, place="town", light="noon", move="push", fx="", who=None, face="flat", x=0.5, **kw):
    s = {"say": say, "dur": dur, "place": place, "light": light, "move": move, "fx": fx, **kw}
    if who:
        s["cast"] = [{"who": who, "x": x, "face": face}]
    return s


def plan(idea, genre, out):
    if genre not in GENRES:
        raise ValueError(f"unknown genre {genre!r}. Choose one of: {', '.join(sorted(GENRES))}")
    g, out = GENRES[genre], Path(out)
    if (out / "01-plan.md").exists():
        raise FileExistsError(f"{out} already has a project; nothing was changed")
    out.mkdir(parents=True, exist_ok=True)
    lo, hi = g["shots"]
    a, b = g["seconds"]
    files = {
        "01-plan.md": f"""# {g['name']}: project card

**One sentence:** {idea}

| Default | Value (change anything) |
|---|---|
| Season | 30 episodes, about 4 minutes each |
| Each episode | {lo}-{hi} shots, {a}-{b} seconds per shot |
| Frame | 9:16 vertical, 1080x1920, 24 fps |
| Look | {g['style']} |
| Audience | {g['audience']} |

**Pace for this genre:** {g['pace']}

All names, places and powers must be your own. Do not borrow from existing works.

## To write here
1. Title and one-line story
2. Lead, want, wound, secret
3. Rival structure and how it escalates
4. World rules, three at most
5. Payoff map: the hook and the cliffhanger of every episode
""",
        "02-assets.md": f"""# Asset library

One entry per recurring person, prop, place and effect, so every shot stays consistent.

For each, write an image prompt in this order: subject, look ({g['style']}), clothes or materials, three-view or wide shot, plain background, no text.
""",
        "03-episodes.md": """# Episode scripts

Write three episodes at a time. For each: cold open in the first 3 seconds, one reversal per minute, end on a question.

Format: `Scene | who | line | what we see`.
""",
        "04-director.md": f"""# Director handbook, one episode

{lo}-{hi} shots, {a}-{b} seconds each. {g['pace']}

For each shot: number, seconds, framing, camera move, who, line, image prompt, video prompt, sound.

Then put the first 20 to 70 seconds in `story.json` and run `python shortdrama.py render story.json` to see the timing as a moving animatic before you pay for any generated video.
""",
        "05-publish.md": """# Publish pack, one episode

Title, three alternates, cover text, description and tags. Do not promise what the episode does not deliver.
""",
    }
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
    story = {"title": idea[:60], "genre": genre, "size": [540, 960], "fps": 24, "shots": [
        _shot(idea + ".", 3.5, "town", "noon", "push", "flash", "lead", "shock", 0.4),
        _shot("Everyone laughs.", 2.0, "town", "noon", "pan_left", "", "lead", "worry", 0.6),
        _shot("You see, nobody asked why.", 3.0, "night", "night", "push", "stars", "lead", "flat", 0.5),
        _shot("Now they know.", 2.0, "field", "golden", "kick", "dust", "lead", "laugh", 0.5)]}
    (out / "story.json").write_text(json.dumps(story, indent=1), encoding="utf-8")
    return out


# ---------- check and lint ----------
def check_story(st):
    out = []
    shots = st.get("shots") or []
    if not shots:
        return ["no shots: add at least one to \"shots\""]
    for i, s in enumerate(shots, 1):
        if not isinstance(s.get("dur"), (int, float)) or s["dur"] <= 0:
            out.append(f"shot {i}: dur must be a positive number of seconds")
        for key, allowed in (("place", PLACES), ("light", tuple(LIGHTS)), ("move", MOVES), ("fx", FX)):
            if s.get(key, allowed[0]) not in allowed:
                out.append(f"shot {i}: {key} {s.get(key)!r} is not one of {', '.join(a for a in allowed if a)}")
        for c in s.get("cast", []):
            if c.get("face", "flat") not in FACES:
                out.append(f"shot {i}: face {c.get('face')!r} is not one of {', '.join(FACES)}")
    return out


CTA = re.compile(r"\b(subscribe|follow (me|us|for)|like and|link in bio|comment below|smash)\b", re.I)


def lint_script(text, seconds=None):
    """The measured formula: a hook that states the paradox at once, 3.5-4.1 words a second, a pivot, a short last line and no sign-off."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    first = re.split(r"(?<=[.!?])\s", lines[0])[0] if lines else ""
    words = len(re.findall(r"[\w'-]+", text))
    n = len(re.findall(r"[\w'-]+", first))
    out = [{"rule": "hook", "ok": 6 <= n <= 18 and not re.match(r"(hello|hi|hey|welcome|today|in this)\b", first, re.I), "note": f"first sentence is {n} words; state the paradox in 6-18 words with no greeting"},
           {"rule": "pivot", "ok": bool(re.search(r"\b(you see|here's the thing|but here's why|turns out)\b", text, re.I)), "note": "turn to the real reason with \"You see,\""}]
    last = lines[-1] if lines else ""
    out.append({"rule": "ending", "ok": not CTA.search(last) and len(last.split()) <= 16, "note": "end on the twist: short last line, no call to action"})
    if seconds:
        wps = words / seconds
        out.append({"rule": "pace", "ok": 3.0 <= wps <= 4.5, "note": f"{wps:.1f} words a second; the reference shorts run 3.5-4.1"})
    return out


def lint_story(st):
    return lint_script("\n".join(s.get("say", "") for s in st["shots"]), sum(s["dur"] for s in st["shots"]))


# ---------- motion ----------
def ease_out(t):
    """Peak speed in the first frame, settling after: the measured camera burst."""
    return 1 - (1 - min(max(t, 0), 1)) ** 3


def word_times(say, dur):
    words = say.split()
    if not words:
        return []
    weights = [len(w) + 2 for w in words]
    total, t, out = sum(weights), 0.0, []
    for w, k in zip(words, weights):
        d = dur * k / total
        out.append((w, t, t + d))
        t += d
    return out


# ---------- sound: an original march, synthesized ----------
def _tone(freq, dur, kind="saw"):
    t = np.arange(int(dur * RATE)) / RATE
    env = np.minimum(1, t * 80) * np.exp(-t * 5)
    if kind == "sin":
        return np.sin(2 * np.pi * freq * t) * env
    return (2 * ((t * freq) % 1) - 1) * env * 0.5 + np.sin(2 * np.pi * freq * t) * env * 0.5


def _drum(dur, tone, noise, decay, seed):
    n = int(dur * RATE)
    t = np.arange(n) / RATE
    r = np.random.default_rng(seed)
    return (np.sin(2 * np.pi * tone * t) * (1 - noise) + r.uniform(-1, 1, n) * noise) * np.exp(-t * decay)


def score(st):
    """March, plus a sound for each fx. Length is exactly the story's length."""
    total = sum(s["dur"] for s in st["shots"])
    n = int(total * RATE)
    out = np.zeros(n)

    def put(a, at, gain):
        i = int(at * RATE)
        if i < n:
            j = min(n, i + len(a))
            out[i:j] += a[: j - i] * gain

    beat = 60 / 112
    bass = [130.8, 98.0, 110.0, 87.3]
    tune = [523.3, 659.3, 784.0, 659.3, 587.3, 698.5, 880.0, 698.5, 659.3, 784.0, 1046.5, 784.0, 587.3, 493.9, 392.0, 493.9]
    b, t = 0, 0.0
    while t < total:
        put(_tone(bass[(b // 4) % 4], beat * 0.9, "sin"), t, 0.32)
        if b % 2 == 0:
            put(_drum(0.25, 70, 0.1, 22, b), t, 0.5)
        else:
            put(_drum(0.16, 200, 0.75, 30, b), t, 0.3)
        put(_tone(tune[b % 16], beat * 0.8), t, 0.14)
        b, t = b + 1, t + beat
    t = 0.0
    for i, s in enumerate(st["shots"]):
        fx = s.get("fx", "")
        if fx in ("flash", "shake") or s.get("move") == "kick":
            put(_drum(0.5, 55, 0.3, 9, i), t, 0.8)
        if fx == "dust":
            put(_drum(0.6, 90, 0.9, 7, i), t, 0.35)
        if fx == "stars":
            for k, f in enumerate((1318.5, 1568.0, 2093.0)):
                put(_tone(f, 0.5, "sin"), t + k * 0.09, 0.16)
        if fx == "notes":
            for k, f in enumerate((784.0, 880.0, 987.8)):
                put(_tone(f, 0.25), t + k * 0.12, 0.14)
        t += s["dur"]
    fade = min(n, int(0.25 * RATE))
    if fade:
        out[-fade:] *= np.linspace(1, 0, fade)
    peak = abs(out).max()
    return out / peak * 0.8 if peak else out


def write_wav(path, a):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def read_wav(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").astype(float)


def mix(music, voice):
    """Duck the music under the voice by about 8 dB, the measured bed level. Length stays the music's."""
    v = np.zeros(len(music))
    m = min(len(v), len(voice))
    v[:m] = voice[:m]
    win = int(0.15 * RATE)
    level = np.convolve(np.abs(v), np.ones(win) / win, "same")
    duck = 1 - 0.6 * (level > 0.01)
    duck = np.convolve(duck, np.ones(win) / win, "same")
    out = music * duck + v
    peak = abs(out).max()
    return out / peak * 0.95 if peak > 0.95 else out


# ---------- picture ----------
def _font(size, bold=True):
    for name in (("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


INK = (38, 26, 44)


def _shade(c, k):
    return tuple(int(min(255, v * k)) for v in c)


def _grade(img, light):
    """Warm key and cool shadow: multiply the world by the light."""
    tint = LIGHTS[light][2]
    r, g, b = img.convert("RGB").split()
    rgb = Image.merge("RGB", tuple(ch.point(lambda v, k=k: min(255, int(v * k / 255))) for ch, k in zip((r, g, b), tint)))
    if img.mode == "RGBA":
        rgb.putalpha(img.getchannel("A"))
    return rgb


def _sky(w, h, light, rng):
    top, bot = LIGHTS[light][:2]
    grad = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None] * (1 - grad) + np.array(bot)[None, None] * grad).repeat(w, 1).astype("uint8")
    img = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if light == "night":
        for _ in range(w * h // 2600):
            x, y, r = rng.randrange(w), rng.randrange(int(h * 0.7)), rng.choice((1, 1, 2))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, rng.randrange(130, 255)))
        d.ellipse([w * 0.7, h * 0.08, w * 0.7 + h * 0.09, h * 0.17], fill=(250, 244, 214, 255))
    else:
        for _ in range(9):
            x, y, s = rng.randrange(w), rng.randrange(int(h * 0.45)), rng.randrange(h // 22, h // 10)
            for k in range(5):
                d.ellipse([x + k * s * 0.7, y - rng.randrange(s // 2 + 1), x + k * s * 0.7 + s * 1.5, y + s * 0.7], fill=(255, 255, 255, 120))
    return img.filter(ImageFilter.GaussianBlur(max(1, h // 400)))


def _house(d, x, base, w, h, wall, roof, lit, u, rng):
    """A hand-painted house with ink lines."""
    ink = max(1, u // 3)
    d.rectangle([x, base - h, x + w, base], fill=wall, outline=INK, width=ink)
    for _ in range(int(w * h / (u * u * 40))):  # brush dabs
        px, py = rng.randrange(int(x), int(x + w)), rng.randrange(int(base - h), int(base))
        d.rectangle([px, py, px + u, py + u // 2], fill=_shade(wall, rng.uniform(0.9, 1.08)))
    d.polygon([(x - w * 0.08, base - h), (x + w / 2, base - h - w * 0.55), (x + w * 1.08, base - h)], fill=roof, outline=INK, width=ink)
    d.line([(x - w * 0.08, base - h), (x + w * 1.08, base - h)], fill=INK, width=ink)
    cols = max(1, int(w // (u * 5)))
    for c in range(cols):
        for r in range(max(1, int(h // (u * 7)))):
            wx = x + (c + 0.5) * w / cols - u
            wy = base - h + u * 2 + r * u * 7
            d.rectangle([wx, wy, wx + u * 2, wy + u * 3], fill=(255, 216, 120) if lit else (72, 92, 118), outline=INK, width=ink)
    d.rectangle([x + w / 2 - u * 1.3, base - u * 5, x + w / 2 + u * 1.3, base], fill=_shade(roof, 0.7), outline=INK, width=ink)


WALLS = [(232, 196, 148), (214, 160, 120), (238, 214, 170), (196, 176, 150), (226, 184, 166)]
ROOFS = [(178, 74, 52), (150, 64, 60), (120, 80, 70), (86, 104, 130)]


def _tower(d, cx, base, h, tilt, u):
    """The famous prop: stacked white arcades, leaning by `tilt` degrees."""
    ink = max(1, u // 3)
    w = h * 0.2
    lean = math.tan(math.radians(tilt))
    floors = 8
    fh = h / floors
    for i in range(floors):
        y0, y1 = base - i * fh, base - (i + 1) * fh
        x0, x1 = cx + lean * (base - y0), cx + lean * (base - y1)
        hw = w / 2 * (0.82 if i == floors - 1 else 1)
        d.polygon([(x0 - hw, y0), (x0 + hw, y0), (x1 + hw, y1), (x1 - hw, y1)], fill=(244, 236, 214), outline=INK)
        for k in range(5):
            ax = x0 - hw + (k + 0.5) * 2 * hw / 5 + (x1 - x0) * 0.5
            ay = (y0 + y1) / 2
            d.rounded_rectangle([ax - hw * 0.1, ay - fh * 0.3, ax + hw * 0.1, ay + fh * 0.32], radius=max(1, int(hw * 0.08)), fill=(142, 134, 134), outline=INK, width=ink)
        d.line([(x1 - hw * 1.08, y1), (x1 + hw * 1.08, y1)], fill=INK, width=ink + 1)


def build_layers(place, light, w, h, seed, props=()):
    """Far to near, wider than the frame so the camera can travel. Far layers are softened, as a lens would."""
    rng = random.Random(seed)
    W, u = int(w * 2), max(2, h // 160)
    ground = int(h * 0.74)
    transparent = (0, 0, 0, 0)
    far = Image.new("RGBA", (W, h), transparent)
    mid = Image.new("RGBA", (W, h), transparent)
    near = Image.new("RGBA", (W, h), transparent)
    df, dm, dn = ImageDraw.Draw(far), ImageDraw.Draw(mid), ImageDraw.Draw(near)
    lit = light == "night"
    if place == "room":
        sky = Image.new("RGB", (W, h), (120, 88, 72))
        d = ImageDraw.Draw(sky)
        for x in range(0, W, u * 16):
            d.rectangle([x, 0, x + u * 15, ground], fill=(212, 176, 130) if (x // (u * 16)) % 2 else (204, 166, 122), outline=_shade(INK, 2))
        d.rectangle([W * 0.4, h * 0.2, W * 0.6, h * 0.48], fill=LIGHTS[light][1], outline=INK, width=u)
        d.line([(W * 0.5, h * 0.2), (W * 0.5, h * 0.48)], fill=INK, width=u)
        floor_col = (136, 92, 62)
    else:
        sky = _sky(W, h, light, rng)
        floor_col = {"town": (172, 150, 120), "field": (116, 170, 82), "night": (88, 110, 110)}[place]
        hills = [(x, ground - h * 0.14 - math.sin(x / W * 11 + seed) * h * 0.05) for x in range(0, W + 8, 8)]
        df.polygon([(0, ground)] + hills + [(W, ground)], fill=(120, 158, 132, 255))
        if place in ("town", "night"):
            x = rng.randrange(0, u * 8)
            while x < W:
                hw, hh = rng.randrange(u * 22, u * 36), rng.randrange(int(h * 0.12), int(h * 0.26))
                _house(df, x, ground - u, hw, hh, _shade(rng.choice(WALLS), 0.82), _shade(rng.choice(ROOFS), 0.85), lit, u, rng)
                x += hw + rng.randrange(u * 2, u * 9)
            x = rng.randrange(0, u * 40)
            while x < W:
                hw, hh = rng.randrange(u * 34, u * 54), rng.randrange(int(h * 0.2), int(h * 0.36))
                _house(dm, x, ground, hw, hh, rng.choice(WALLS), rng.choice(ROOFS), lit, u, rng)
                x += hw + rng.randrange(u * 46, u * 90)
        else:
            for _ in range(14):
                tx, ty = rng.randrange(W), ground - rng.randrange(0, u * 10)
                dm.rectangle([tx - u, ty - u * 12, tx + u, ty], fill=(104, 72, 48), outline=INK)
                dm.ellipse([tx - u * 8, ty - u * 28, tx + u * 8, ty - u * 9], fill=(70, 146, 86), outline=INK, width=max(1, u // 3))
    if "tower" in props:
        _tower(dm, W * 0.5, ground, h * 0.6, float(props["tower"]) if isinstance(props, dict) else 4.0, u)
    floor = Image.new("RGBA", (W, h), transparent)
    fd = ImageDraw.Draw(floor)
    fd.rectangle([0, ground, W, h], fill=(*floor_col, 255))
    for _ in range(W // 7):
        px, py = rng.randrange(W), rng.randrange(ground, h)
        fd.rectangle([px, py, px + u * 3, py + u], fill=(*_shade(floor_col, rng.uniform(0.85, 1.12)), 255))
    fd.line([(0, ground), (W, ground)], fill=INK, width=max(1, u // 2))
    if place == "town":
        for _ in range(6):
            bx = rng.randrange(W)
            dn.rectangle([bx, h - u * 18, bx + u * 14, h], fill=(120, 80, 52), outline=INK, width=max(1, u // 2))
    far = far.filter(ImageFilter.GaussianBlur(max(1, h // 480)))
    return [(_grade(sky, light), 0.12), (_grade(far, light), 0.3), (_grade(mid, light), 0.6), (_grade(floor, light), 1.0), (_grade(near, light), 1.5)]


def card(name, face, h, light, blink=False):
    """A flat bean-head cartoon with stick limbs and an ink outline, lit by the scene."""
    s = 4
    H = h * s
    W = int(H * 0.6)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    shirt, skin = PALETTE[sum(map(ord, name)) % len(PALETTE)]
    ink = max(2, H // 90)
    cx = W // 2
    limb = max(3, H // 40)
    for side in (-1, 1):
        d.line([(cx + side * W * 0.1, H * 0.74), (cx + side * W * 0.14, H * 0.96)], fill=INK, width=limb)
        d.line([(cx + side * W * 0.14, H * 0.96), (cx + side * W * 0.22, H * 0.97)], fill=INK, width=limb)
        d.line([(cx + side * W * 0.22, H * 0.5), (cx + side * W * 0.38, H * 0.66 if face != "shock" else H * 0.4)], fill=INK, width=limb)
    d.rounded_rectangle([cx - W * 0.22, H * 0.44, cx + W * 0.22, H * 0.78], radius=H // 24, fill=shirt, outline=INK, width=ink)
    hx, hy, hw, hh = cx, H * 0.26, W * 0.3, H * 0.23
    d.ellipse([hx - hw, hy - hh, hx + hw, hy + hh], fill=skin, outline=INK, width=ink)
    d.pieslice([hx - hw, hy - hh, hx + hw, hy + hh * 0.2], 180, 360, fill=_shade(shirt, 0.45), outline=INK, width=ink)
    ey = hy + hh * 0.08
    er = H // 42
    for side in (-1, 1):
        ex = hx + side * hw * 0.42
        if blink or face == "laugh":
            d.arc([ex - er, ey - er, ex + er, ey + er], 200, 340, fill=INK, width=ink)
        else:
            k = 1.4 if face == "shock" else 1
            d.ellipse([ex - er * k, ey - er * k, ex + er * k, ey + er * k], fill="white", outline=INK, width=ink // 2 or 1)
            d.ellipse([ex - er * 0.5, ey - er * 0.5, ex + er * 0.5, ey + er * 0.5], fill=INK)
    my = hy + hh * 0.56
    mw = hw * 0.42
    if face in ("happy", "laugh"):
        d.chord([hx - mw, my - mw * 0.7, hx + mw, my + mw * 0.7], 10, 170, fill=(170, 50, 60) if face == "laugh" else skin, outline=INK, width=ink)
    elif face == "shock":
        d.ellipse([hx - mw * 0.5, my - mw * 0.6, hx + mw * 0.5, my + mw * 0.6], fill=(120, 30, 44), outline=INK, width=ink)
    elif face == "worry":
        d.arc([hx - mw, my, hx + mw, my + mw], 200, 340, fill=INK, width=ink)
    else:
        d.line([(hx - mw, my), (hx + mw, my)], fill=INK, width=ink)
    return _grade(im.resize((W // s, h), Image.LANCZOS), light)


# ---------- a frame ----------
class Renderer:
    def __init__(self, st, captions=True):
        self.st, self.captions = st, captions
        self.w, self.h = st.get("size", [540, 960])
        self.fps = st.get("fps", 24)
        self.shots, t = [], 0.0
        self.total = sum(s["dur"] for s in st["shots"])
        self._layers, self._cards = {}, {}
        for i, s in enumerate(st["shots"]):
            self.shots.append((t, s, i))
            t += s["dur"]
        self.font = _font(max(12, self.h // 17))

    def layers(self, s, i):
        props = s.get("props") or {}
        key = (s.get("place", "town"), s.get("light", "noon"), json.dumps(props, sort_keys=True), s.get("set", 0))
        if key not in self._layers:
            self._layers[key] = build_layers(key[0], key[1], self.w, self.h, 7 + s.get("set", 0), props)
        return self._layers[key]

    def camera(self, s, u):
        """Camera holds most of the time; moves are ease-out bursts with a slow push under them."""
        e = ease_out(u * 3)
        move, zoom, x = s.get("move", "hold"), 1.0, 0.0
        if move == "push":
            zoom = 1 + 0.05 * u + 0.05 * e
        elif move == "pull":
            zoom = 1.12 - 0.1 * e
        elif move == "pan_left":
            x = -0.22 * e
        elif move == "pan_right":
            x = 0.22 * e
        elif move == "kick":
            zoom = 1.14 - 0.12 * e
        return zoom, x

    def world(self, s, i, u):
        zoom, cam = self.camera(s, u)
        out = None
        sw, sh = int(self.w / zoom), int(self.h / zoom)
        y0 = (self.h - sh) // 2 + (self.h - sh) // 4
        for layer, depth in self.layers(s, i):
            W = layer.width
            left = int((W - sw) / 2 + cam * self.w * depth)
            left = max(0, min(W - sw, left))
            part = layer.crop((left, y0, left + sw, y0 + sh))
            if part.mode == "RGB":
                out = part.copy()
            else:
                out.paste(part, (0, 0), part)
        for c in s.get("cast", []):
            self.draw_cast(out, c, s, cam, zoom, sw, sh, u, y0, i)
        return out.resize((self.w, self.h), Image.BILINEAR)

    def draw_cast(self, out, c, s, cam, zoom, sw, sh, u, y0, i):
        h = int(self.h * 0.46 * c.get("scale", 1))
        t = u * s["dur"]
        blink = int(t * 2.6 + i) % 7 == 0 and (t * 2.6 + i) % 1 < 0.35
        key = (c.get("who", "a"), c.get("face", "flat"), s.get("light", "noon"), h, blink)
        if key not in self._cards:
            self._cards[key] = card(key[0], key[1], h, key[2], blink)
        im = self._cards[key]
        foot = int(self.h * 0.9)
        x = int(c.get("x", 0.5) * self.w - im.width / 2 - cam * self.w)
        bob = int(abs(math.sin(t * 5)) * self.h * 0.006)
        ImageDraw.Draw(out, "RGBA").ellipse([x + im.width * 0.15 - (self.w - sw) / 2, foot - y0 - self.h // 90, x + im.width * 0.85 - (self.w - sw) / 2, foot - y0 + self.h // 90], fill=(20, 14, 30, 90))
        out.paste(im, (int(x - (self.w - sw) / 2), foot - h - bob - y0), im)

    def effects(self, img, s, i, u):
        fx, t, d = s.get("fx", ""), u * s["dur"], ImageDraw.Draw(img, "RGBA")
        rng = random.Random(i * 13 + 1)
        w, h = self.w, self.h
        if fx == "dust":
            for k in range(26):
                a, sp = rng.uniform(math.pi, 2 * math.pi), rng.uniform(0.2, 0.6)
                r = (t * sp) * w
                x, y = w / 2 + math.cos(a) * r, h * 0.88 + math.sin(a) * r * 0.5
                q = max(0, 1 - t * 0.9)
                sz = rng.uniform(0.02, 0.06) * w * (1 + t)
                d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(222, 204, 172, int(190 * q)))
        elif fx in ("stars", "notes"):
            for k in range(14):
                x, y = rng.uniform(0.1, 0.9) * w, rng.uniform(0.15, 0.6) * h - t * h * 0.03
                on = 0.5 + 0.5 * math.sin(t * 6 + k)
                r = rng.uniform(0.006, 0.016) * w * (1 + on)
                col = (255, 244, 170, int(90 + 160 * on))
                if fx == "stars":
                    d.polygon([(x, y - r * 2), (x + r * 0.5, y - r * 0.5), (x + r * 2, y), (x + r * 0.5, y + r * 0.5), (x, y + r * 2), (x - r * 0.5, y + r * 0.5), (x - r * 2, y), (x - r * 0.5, y - r * 0.5)], fill=col)
                else:
                    d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=col)
                    d.line([(x + r, y), (x + r, y - r * 3)], fill=col, width=max(1, int(r / 2)))
        if fx == "flash" and t < 0.17:
            img = Image.blend(img, Image.new("RGB", img.size, "white"), 1 - t / 0.17)
        if (fx == "shake" or s.get("move") == "kick") and t < 0.3:
            off = int(math.sin(t * 90) * (0.3 - t) * h * 0.05)
            img = ImageChops.offset(img, 0, off)
        return img

    def caption(self, img, s, t):
        for word, a, b in word_times(s.get("say", ""), s["dur"]):
            if a <= t < b:
                d = ImageDraw.Draw(img)
                d.text((self.w / 2, self.h * 0.66), word.strip(",.;:").upper(), font=self.font, fill="white", anchor="mm", stroke_width=max(1, self.h // 200), stroke_fill=(10, 8, 16))
                return

    def shot_at(self, t):
        for start, s, i in reversed(self.shots):
            if t >= start:
                return start, s, i
        return self.shots[0]

    def frame(self, t):
        start, s, i = self.shot_at(min(t, self.total - 1e-6))
        u = min(1, (t - start) / s["dur"])
        img = self.world(s, i, u)
        # a place change dissolves over 7 frames; the same place stays one continuous move
        xfade = 7 / self.fps
        if i and t - start < xfade and self.shots[i - 1][1].get("place") != s.get("place"):
            ps, ss, si = self.shots[i - 1]
            img = Image.blend(self.world(ss, si, 1.0), img, (t - start) / xfade)
        img = self.effects(img, s, i, u)
        if self.captions:
            self.caption(img, s, t - start)
        return img


# ---------- render ----------
def contact_sheet(frames, out, cols=6):
    w, h = frames[0].size
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8), (13, 17, 23))
    for i, f in enumerate(frames):
        sheet.paste(f, (8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + 8)))
    sheet.save(out, optimize=True)


def render(st, out, voice=None, captions=True, seconds=None):
    problems = check_story(st)
    if problems:
        raise ValueError("\n".join(problems))
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found. Install it and put it on your PATH.")
    if seconds:  # keep the first shots that fit, for a quick look
        kept, used = [], 0.0
        for s in st["shots"]:
            if used >= seconds:
                break
            kept.append(s)
            used += s["dur"]
        st = {**st, "shots": kept}
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    r = Renderer(st, captions)
    wav = out.with_name(out.stem + "_mix.wav")
    music = score(st)
    write_wav(wav, mix(music, read_wav(voice)) if voice else music)
    n = round(r.total * r.fps)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{r.w}x{r.h}", "-r", str(r.fps), "-i", "-", "-i", str(wav),
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    pick = {min(n - 1, int((k + 0.5) * n / 12)) for k in range(12)}
    thumbs = []
    for f in range(n):
        im = r.frame(f / r.fps)
        ff.stdin.write(im.tobytes())
        if f in pick:
            thumbs.append(im.resize((r.w // 2 or 1, r.h // 2 or 1)))
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg failed")
    contact_sheet(thumbs, out.with_name(out.stem + "_sheet.png"))
    wav.unlink()
    return n, r.total


def main(argv=None):
    ap = argparse.ArgumentParser(description="Turn one sentence into a vertical animated short, offline.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("genres", help="list the 21 genre templates")
    p = sub.add_parser("plan", help="write a five-stage project from one sentence")
    p.add_argument("idea")
    p.add_argument("--genre", default="dushi")
    p.add_argument("--out", default="my-drama")
    l = sub.add_parser("lint", help="check a script or story.json against the formula")
    l.add_argument("file")
    l.add_argument("--seconds", type=float)
    c = sub.add_parser("render", help="render story.json to mp4 and a contact sheet")
    c.add_argument("story")
    c.add_argument("--out")
    c.add_argument("--voice", help="a voice recording to mix in; music ducks under it")
    c.add_argument("--no-captions", action="store_true")
    c.add_argument("--seconds", type=float, help="only the first shots that fit, for a quick look")
    d = sub.add_parser("demo", help="render the bundled short")
    d.add_argument("--out", default="out/tower.mp4")
    d.add_argument("--seconds", type=float)
    a = ap.parse_args(argv)
    if a.cmd == "genres":
        for k, g in sorted(GENRES.items()):
            print(f"{k:<11} {g['name']:<22} {g['shots'][0]}-{g['shots'][1]} shots, {g['seconds'][0]}-{g['seconds'][1]} s  {g['style']}")
        return 0
    if a.cmd == "plan":
        try:
            out = plan(a.idea, a.genre, a.out)
        except (ValueError, FileExistsError) as e:
            sys.exit(str(e))
        print(f"project: {out}\nnext: fill 01-plan.md, then edit story.json and run: python shortdrama.py render {out / 'story.json'}")
        return 0
    if a.cmd == "lint":
        try:
            text = Path(a.file).read_text(encoding="utf-8")
            rules = lint_story(json.loads(text)) if a.file.endswith(".json") else lint_script(text, a.seconds)
        except (OSError, ValueError) as e:
            sys.exit(f"cannot read {a.file}: {e}")
        for r in rules:
            print(f"{'ok ' if r['ok'] else 'FIX'} {r['rule']:<7} {r['note']}")
        return 0 if all(r["ok"] for r in rules) else 1
    path = HERE / "examples" / "tower" / "story.json" if a.cmd == "demo" else Path(a.story)
    try:
        st = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {path}: {e}")
    out = Path(a.out or path.with_suffix(".mp4"))
    t = time.perf_counter()
    try:
        n, total = render(st, out, getattr(a, "voice", None), not getattr(a, "no_captions", False), a.seconds)
    except (ValueError, RuntimeError) as e:
        sys.exit(str(e))
    took = time.perf_counter() - t
    print(f"{out}: {total:.1f} s, {n} frames, {st.get('size', [540, 960])[0]}x{st.get('size', [540, 960])[1]}, rendered in {took:.1f} s")
    print(f"sheet: {out.with_name(out.stem + '_sheet.png')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
