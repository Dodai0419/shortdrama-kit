"""Time a render of the bundled short. Usage: python bench/bench.py [seconds]"""
import json, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import shortdrama as s

st = json.loads((s.HERE / "examples" / "tower" / "story.json").read_text(encoding="utf-8"))
limit = float(sys.argv[1]) if len(sys.argv) > 1 else None
with tempfile.TemporaryDirectory() as d:
    t, c = time.perf_counter(), time.process_time()
    n, total = s.render(st, Path(d) / "t.mp4", seconds=limit)
    wall, cpu = time.perf_counter() - t, time.process_time() - c
print(f"{total:.1f} s of video, {n} frames, 540x960: wall {wall:.1f} s ({n / wall:.1f} frames a second), Python CPU {cpu:.1f} s")
