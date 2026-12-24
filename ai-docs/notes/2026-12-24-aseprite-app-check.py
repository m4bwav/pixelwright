"""Opens pixelwright's Aseprite exports in the real Aseprite, in batch mode, and compares them.

Run: python 2026-12-24-aseprite-app-check.py <extracted release> <Aseprite executable> <new scratch folder>
Exits 1 when any line says FAIL. Fixtures come from 2026-12-24-wiki-verify-aseprite.py, which runs first.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

release, app, work = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve()
pxw = release / "skills/pixelwright/scripts/pxw.py"
failed = []


def run(*cmd):
    return subprocess.run([str(c) for c in cmd], cwd=work, capture_output=True, text=True, timeout=120)


def ase(*args):
    r = run(app, "-b", *args)
    if r.returncode:
        raise SystemExit(f"Aseprite failed: {args}\n{r.stdout}{r.stderr}")
    return r.stdout


def check(label, ok):
    print(("ok    " if ok else "FAIL  ") + label)
    if not ok:
        failed.append(label)


def same(a, b):
    return a.size == b.size and a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes()


subprocess.run([sys.executable, str(Path(__file__).with_name("2026-12-24-wiki-verify-aseprite.py")), str(release),
                str(work)], check=True, stdout=subprocess.DEVNULL)
print(run(app, "--version").stdout.strip())
print("pixelwright " + run(sys.executable, pxw, "--version").stdout.strip())

WANT = {"walk": ([100, 80, 100, 80], [("walk", 0, 3, "forward")]),
        "strip": ([100] * 4, [("idle", 0, 1, "pingpong"), ("walk", 2, 3, "forward")])}
for name, (durations, tags) in WANT.items():
    ase(f"{name}.aseprite", "--list-tags", "--list-layers", "--data", f"{name}.json", "--format", "json-array",
        "--sheet", f"{name}-sheet.png")
    d = json.loads((work / f"{name}.json").read_text(encoding="utf-8"))
    sheet = Image.open(work / f"{name}-sheet.png")
    boxes = [f["frame"] for f in d["frames"]]
    check(f"{name}: 4 frames, every pixel equal", len(boxes) == 4 and all(
        same(sheet.crop((b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"])), Image.open(work / f"walk{i}.png"))
        for i, b in enumerate(boxes)))
    check(f"{name}: timings {durations}", [f["duration"] for f in d["frames"]] == durations)
    check(f"{name}: tags {tags}",
          [(t["name"], t["from"], t["to"], t["direction"]) for t in d["meta"]["frameTags"]] == tags)
    check(f"{name}: one layer, Layer 1", [x["name"] for x in d["meta"]["layers"]] == ["Layer 1"])

run(sys.executable, pxw, "palette", "walk0.png", "q.png", "--palette", "pico-8", "--gpl", "pico.gpl")
ase("q.png", "--palette", "pico.gpl", "--color-mode", "indexed", "--save-as", "x.aseprite")
ase("x.aseprite", "--save-as", "x.png")
check("palette --gpl loads; the indexed file keeps every pixel",
      Image.open(work / "x.png").mode == "P" and same(Image.open(work / "x.png"), Image.open(work / "q.png")))

(work / "edit.lua").write_text("""local s = app.open("walk.aseprite")
local cel = s.cels[1]
local img = cel.image:clone()
img:drawPixel(6 - cel.position.x, 7 - cel.position.y, app.pixelColor.rgba(255, 236, 39, 255))
cel.image = img
s:newLayer().name = "hand"
s:saveAs("edited.aseprite")
""", encoding="utf-8")
ase("--script", "edit.lua")
ase("edited.aseprite", "--frame-range", "0,0", "--save-as", "back.png")
t = json.loads(run(sys.executable, pxw, "touchup", "walk0.png", "back.png").stdout)
check("touchup names the one pixel edited in Aseprite",
      (t["changed"], t["recoloured"], t["colours_new"]) == (1, 1, ["ffec27"]))
sys.exit(1 if failed else 0)
