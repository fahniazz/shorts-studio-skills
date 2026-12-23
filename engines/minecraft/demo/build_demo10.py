"""Build a 10-second (300 frames @ 30 fps) version of the demo: same village yard, three shots.

  A  0.0-3.5 s  wide: the hero walks up the path, the villager turns and waves
  B  3.5-7.0 s  over the shoulder: the villager talks, the hero double-takes and points at the cottage
  C  7.0-10 s   crane up and back: both nod/wave as the camera rises to reveal the whole yard

  python demo/build_demo10.py
  npx remotion still src/index.ts McDemo10 out/demo10.png --frame=250
  npx remotion render src/index.ts McDemo10 out/demo10.mp4

Writes (git-ignored, they hold textures from your own game):
  public/mc-preview/demo10/demo-yard/   the staged set
  public/mc-preview/demo10/short/       plan.json + direction.json + silent voice.wav
Needs your manifest first:  python -I tools/mc_extract.py --jar <your Minecraft client .jar>
"""
import json
import subprocess
import sys
import wave

from build_demo import ROOT, FPS, node_stage, yard, yaw

STAGE = ROOT / "public/mc-preview/demo10"
SHORT = STAGE / "short"


def short():
    A, B, C, END = 0, 105, 210, 300
    to_vil = yaw(3.5 - 0.5, -1.5 + 3.5)
    to_hero = yaw(0.5 - 3.5, -3.5 + 1.5)
    shots = {
        "A": {
            "cam": [{"f": 0, "pos": [3.0, 2.6, -21.0], "look": [0.9, 1.8, -3.0], "fov": 50},
                    {"f": B - A, "pos": [3.2, 2.0, -13.0], "look": [1.6, 1.3, -2.0], "fov": 48}],
            "mobs": {"hero": [{"f": 0, "at": [0.5, 0, -9.5], "facing": 0},
                              {"f": 85, "at": [0.5, 0, -3.5], "facing": 0},
                              {"f": 100, "at": [0.5, 0, -3.5], "facing": to_vil}],
                     "vil": [{"f": 0, "at": [3.5, 0, -1.5], "facing": 200}, {"f": 60, "at": [3.5, 0, -1.5], "facing": to_hero}]},
            "acts": {"vil": [{"f": 62, "kind": "wave", "len": 16}]},
        },
        "B": {
            "cam": [{"f": 0, "pos": [-3.45, 1.62, -9.36], "look": [2.0, 0.8, -2.2], "fov": 36},
                    {"f": C - B, "pos": [-3.2, 1.62, -9.0], "look": [2.0, 0.8, -2.2], "fov": 36}],
            "mobs": {"hero": [{"f": 0, "at": [0.5, 0, -3.5], "facing": to_vil}],
                     "vil": [{"f": 0, "at": [3.5, 0, -1.5], "facing": to_hero}]},
            "acts": {"vil": [{"f": 4, "kind": "talk", "len": 30}, {"f": 78, "kind": "nod"}],
                     "hero": [{"f": 36, "kind": "doubleTake", "len": 6}, {"f": 50, "kind": "point", "target": [0.5, 2.0, 6.0], "len": 14}]},
        },
        "C": {  # crane: start low behind the pair, rise up and back to show the cottage, trees and yard
            "cam": [{"f": 0, "pos": [-2.5, 1.9, -9.5], "look": [2.0, 1.1, -2.0], "fov": 44},
                    {"f": END - C, "pos": [-1.0, 9.5, -19.0], "look": [1.5, 2.0, 1.0], "fov": 50}],
            "mobs": {"hero": [{"f": 0, "at": [0.5, 0, -3.5], "facing": to_vil}],
                     "vil": [{"f": 0, "at": [3.5, 0, -1.5], "facing": to_hero}]},
            "acts": {"hero": [{"f": 10, "kind": "nod"}],
                     "vil": [{"f": 30, "kind": "wave", "len": 20}]},
        },
    }
    bounds = {"A": (A, B), "B": (B, C), "C": (C, END)}
    plan_shots = []
    for sid, (s, e) in bounds.items():
        plan_shots.append({"shotId": sid, "take": None, "startSec": s / FPS, "endSec": e / FPS, "startFrame": s, "endFrame": e,
                           "environmentId": "demo-yard", "charactersPresent": [], "narrationText": "",
                           "cameraDirectives": [{"id": f"c{sid}", "startFrame": s, "endFrame": e, "action": "camera.hold", "anchor": None, "params": {}, "sourceRefs": []}],
                           "animationEvents": [], "continuityState": [], "skipped": []})
    plan = {"schemaVersion": "1.0.0", "kind": "AnimationPlan", "script": {"file": "", "sha256": ""}, "fps": FPS,
            "generatedBy": {"backend": "skill", "model": "demo10"}, "shots": plan_shots}
    SHORT.mkdir(parents=True, exist_ok=True)
    (SHORT / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    (SHORT / "direction.json").write_text(json.dumps({"shots": shots}, indent=1), encoding="utf-8")
    with wave.open(str(SHORT / "voice.wav"), "wb") as w:  # silent stand-in for a voice-over
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
        w.writeframes(b"\0\0" * int(48000 * END / FPS))
    print(f"wrote {SHORT.relative_to(ROOT).as_posix()}/ plan.json, direction.json, voice.wav ({END} frames = {END / FPS:.0f} s)")


def main():
    r = subprocess.run([sys.executable, "scripts/mc_fx_textures.py"], cwd=ROOT)
    if r.returncode:
        raise SystemExit("mc_fx_textures.py failed (is the manifest there? see the README)")
    work = ROOT / "out/demo10-sets"
    work.mkdir(parents=True, exist_ok=True)
    y = work / "demo-yard.voxel.json"
    s = yard()
    for mob in s["mobs"]:  # the original voxel pack (tools/make_voxel_pack.py) ships its own "hero" skin, no steve
        if mob["mob"] == "player":
            mob["variant"] = "wide/hero"
    y.write_text(json.dumps(s, indent=1), encoding="utf-8")
    node_stage(y, STAGE / "demo-yard")
    short()


if __name__ == "__main__":
    main()
