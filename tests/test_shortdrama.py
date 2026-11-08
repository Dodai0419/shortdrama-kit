import json, shutil, subprocess, sys, tempfile, unittest, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shortdrama as s

TINY = {"title": "tiny", "size": [90, 160], "fps": 12, "shots": [
    {"say": "A man sells the moon for one coin.", "dur": 0.5, "place": "town", "light": "noon", "cast": [{"who": "man", "x": 0.4, "face": "happy"}], "move": "push", "fx": "flash"},
    {"say": "You see, nobody owns it.", "dur": 0.5, "place": "night", "light": "night", "move": "pan_left", "fx": "stars"}]}
FORMULA = "A man walked into a bank and asked to borrow the sun for a day.\nThe clerk laughs. The clerk stops laughing.\nYou see, he had read the contract.\nThe bank still owes him rent."


class Genres(unittest.TestCase):
    def test_all_21_have_what_a_plan_needs(self):
        self.assertEqual(len(s.GENRES), 21)
        for k, g in s.GENRES.items():
            self.assertTrue(g["style"] and g["pace"] and g["name"], k)
            lo, hi = g["shots"]
            self.assertLess(lo, hi, k)
            self.assertTrue(g["seconds"][0] < g["seconds"][1], k)

    def test_values_match_the_source_templates(self):
        self.assertEqual(s.GENRES["wuxia"]["shots"], (24, 36))
        self.assertEqual(s.GENRES["wuxia"]["seconds"], (3, 12))
        self.assertEqual(s.GENRES["dushi"]["shots"], (38, 54))
        self.assertEqual(s.GENRES["jiating"]["seconds"], (5, 14))

    def test_published_text_is_english_only(self):
        self.assertTrue(json.dumps(s.GENRES, ensure_ascii=False).isascii())


class Plan(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)

    def test_writes_the_five_stage_project(self):
        out = s.plan("A cook finds a sword in the rice", "wuxia", self.d / "p")
        names = {p.name for p in out.iterdir()}
        self.assertLessEqual({"01-plan.md", "02-assets.md", "03-episodes.md", "04-director.md", "05-publish.md", "story.json"}, names)
        text = (out / "01-plan.md").read_text(encoding="utf-8")
        self.assertIn("A cook finds a sword in the rice", text)
        self.assertIn("24-36 shots", text)
        self.assertEqual(s.check_story(json.loads((out / "story.json").read_text(encoding="utf-8"))), [])

    def test_unknown_genre_names_the_choices(self):
        with self.assertRaises(ValueError) as e:
            s.plan("x", "nope", self.d / "p")
        self.assertIn("wuxia", str(e.exception))

    def test_does_not_overwrite_an_existing_project(self):
        s.plan("x", "wuxia", self.d / "p")
        (self.d / "p" / "01-plan.md").write_text("mine", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            s.plan("y", "wuxia", self.d / "p")
        self.assertEqual((self.d / "p" / "01-plan.md").read_text(encoding="utf-8"), "mine")


class Lint(unittest.TestCase):
    def rules(self, text, seconds=None):
        return {r["rule"]: r for r in s.lint_script(text, seconds)}

    def test_formula_script_passes(self):
        r = self.rules(FORMULA, seconds=11)
        self.assertTrue(all(x["ok"] for x in r.values()), r)

    def test_slow_start_fails_the_hook(self):
        self.assertFalse(self.rules("Hello everyone and welcome back to my channel where today we talk about many very interesting things in history.\nYou see, it is short.\nThe end.")["hook"]["ok"])

    def test_pace_is_words_per_second(self):
        self.assertFalse(self.rules(FORMULA, seconds=40)["pace"]["ok"])
        self.assertFalse(self.rules(FORMULA, seconds=3)["pace"]["ok"])

    def test_no_pivot_is_reported(self):
        self.assertFalse(self.rules("A man sold the moon.\nIt was cheap.\nThe end.")["pivot"]["ok"])

    def test_call_to_action_at_the_end_fails(self):
        self.assertFalse(self.rules(FORMULA + "\nSubscribe for more.")["ending"]["ok"])

    def test_story_json_is_read_too(self):
        r = {x["rule"]: x for x in s.lint_story(TINY)}
        self.assertIn("pace", r)


class Check(unittest.TestCase):
    def test_a_good_story_has_no_problems(self):
        self.assertEqual(s.check_story(TINY), [])

    def test_problems_are_named_with_the_shot(self):
        bad = {"title": "x", "shots": [{"say": "", "dur": -1, "place": "moonbase", "light": "disco", "move": "spin", "fx": "boom", "cast": [{"who": "a", "face": "nope"}]}]}
        text = "\n".join(s.check_story(bad))
        for word in ("shot 1", "dur", "place", "light", "move", "fx", "face"):
            self.assertIn(word, text)
        self.assertTrue(s.check_story({"title": "x", "shots": []}))


class Motion(unittest.TestCase):
    def test_camera_moves_ease_out_and_settle(self):
        speeds = [abs(s.ease_out((i + 1) / 24) - s.ease_out(i / 24)) for i in range(24)]
        self.assertEqual(max(speeds), speeds[0])
        self.assertLess(speeds[-1], speeds[0] / 5)

    def test_word_timing_covers_the_shot(self):
        t = s.word_times("one two three four", 2.0)
        self.assertEqual(len(t), 4)
        self.assertEqual(t[0][1], 0.0)
        self.assertAlmostEqual(t[-1][2], 2.0)


class Sound(unittest.TestCase):
    def test_score_has_the_exact_length_and_does_not_clip(self):
        a = s.score(TINY)
        self.assertEqual(len(a), int(1.0 * s.RATE))
        self.assertLessEqual(abs(a).max(), 1.0)
        self.assertGreater(abs(a).max(), 0.05)

    def test_voice_ducks_the_music(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        import numpy as np
        v = d / "v.wav"
        s.write_wav(v, 0.5 * np.sin(np.linspace(0, 2000, s.RATE)))
        music = s.score(TINY)
        mixed = s.mix(music, s.read_wav(v))
        self.assertEqual(len(mixed), len(music))
        self.assertLessEqual(abs(mixed).max(), 1.0)
        self.assertLess(abs(s.mix(music, s.read_wav(v)) - s.read_wav(v)[:len(music)]).mean(), abs(music).mean() + 0.01)


class Render(unittest.TestCase):
    def test_writes_a_real_video_with_sound_and_a_sheet(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        out = d / "t.mp4"
        s.render(TINY, out)
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(out)], capture_output=True, text=True).stdout)
        kinds = {x["codec_type"]: x for x in info["streams"]}
        self.assertEqual({"video", "audio"}, set(kinds))
        self.assertEqual((kinds["video"]["width"], kinds["video"]["height"]), (90, 160))
        self.assertAlmostEqual(float(kinds["video"]["duration"]), 1.0, delta=0.2)
        self.assertTrue((d / "t_sheet.png").exists())

    def test_frames_differ_and_are_not_blank(self):
        import numpy as np
        fr = s.Renderer(TINY)
        a, b = np.asarray(fr.frame(0.05)), np.asarray(fr.frame(0.95))
        self.assertGreater(a.std(), 5)
        self.assertGreater(abs(a.astype(int) - b).mean(), 1)

    def test_each_place_and_light_draws(self):
        for place in s.PLACES:
            for light in s.LIGHTS:
                st = {"title": "x", "size": [60, 100], "fps": 6, "shots": [{"say": "go", "dur": 0.2, "place": place, "light": light}]}
                self.assertEqual(s.check_story(st), [])
                s.Renderer(st).frame(0.1)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "shortdrama.py"), *args], capture_output=True, text=True, encoding="utf-8", timeout=400)

    def test_genres_lists_all(self):
        r = self.run_cli("genres")
        self.assertEqual(r.returncode, 0)
        self.assertIn("wuxia", r.stdout)

    def test_bad_story_exits_non_zero(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        f = d / "s.json"
        f.write_text('{"title":"x","shots":[]}', encoding="utf-8")
        r = self.run_cli("render", str(f))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no shots", r.stderr)

    def test_bundled_story_is_valid_and_keeps_the_formula(self):
        st = json.loads((ROOT / "examples" / "tower" / "story.json").read_text(encoding="utf-8"))
        self.assertEqual(s.check_story(st), [])
        rules = {x["rule"]: x for x in s.lint_story(st)}
        self.assertTrue(all(x["ok"] for x in rules.values()), rules)


class BadFiles(unittest.TestCase):
    def test_a_missing_or_broken_file_gives_a_message_not_a_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            broken = Path(d) / "s.json"
            broken.write_text("{nope", encoding="utf-8")
            for args in (["lint", "no-such.json"], ["render", "no-such.json"], ["lint", str(broken)], ["render", str(broken)]):
                r = subprocess.run([sys.executable, str(ROOT / "shortdrama.py"), *args], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 1, args)
                self.assertIn("cannot read", r.stderr)
                self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
