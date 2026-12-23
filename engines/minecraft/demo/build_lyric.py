"""Build the 40 s night lyric short: one night world (lit cottage, torch path, a hill), six shots cut on the phrases,
the song clip as the audio, and timed lyric cards for the LyricMc overlay.

  python demo/build_lyric.py --song <clip.wav> --words <words.json>
  npx remotion render src/index.ts LyricMc out/lyric.mp4

Writes public/mc-preview/lyric/ (night-yard set, short/plan.json, direction.json, voice.wav, lyrics.json).
"""
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "public/mc-preview/lyric"
SHORT = STAGE / "short"
FPS = 30
SET = "night-yard"

# shot frames, cut on the sung phrases (seconds * 30)
SHOTS = [("S1", 0, 132), ("S2", 132, 288), ("S3", 288, 501), ("S4", 501, 699), ("S5", 699, 969), ("S6", 969, 1200)]
DISSOLVE = {"S2": 18, "S3": 15, "S4": 24, "S5": 18, "S6": 30}

# lyric cards = word index ranges in the transcript (inclusive); emphasis words glow
CARDS = [(0, 5), (6, 11), (12, 16), (17, 21), (22, 28), (29, 35), (36, 41), (42, 45), (46, 49), (50, 52), (53, 55)]
FIX = {4: "coffee", 5: "hot,", 11: "pot", 21: "yours"}  # transcription slips, matched to the recording
EMPH = {"yours", "yours,", "heart", "secrets"}


def yaw(dx, dz):  # Minecraft yaw that looks along (dx, dz)
    return round(math.degrees(math.atan2(-dx, dz)), 1)


def world():
    pal = {"g": "grass_block", "d": "dirt", "p": "dirt_path", "c": "cobblestone", "w": "oak_planks", "l": "oak_log",
           "r": "spruce_planks", "gl": "glass", "a": "air", "lv": "oak_leaves", "sg": "short_grass", "po": "poppy",
           "da": "dandelion", "gs": "glowstone", "t": "torch", "tn": "wall_torch[facing=north]",
           "sn": "spruce_stairs[facing=south,half=bottom,shape=straight]",
           "ss": "spruce_stairs[facing=north,half=bottom,shape=straight]"}
    ops = []
    fill = lambda a, b, k: ops.append({"op": "fill", "from": list(a), "to": list(b), "block": k})
    blk = lambda a, k: ops.append({"op": "block", "at": list(a), "block": k})
    fill((-44, -3, -44), (44, -2, 44), "d")
    fill((-44, -1, -44), (44, -1, 44), "g")
    fill((-1, -1, -34), (1, -1, 3), "p")
    # cottage, as in the demo yard, lit from inside
    fill((-4, -1, 4), (4, -1, 10), "w")
    ops.append({"op": "walls", "from": [-4, 0, 4], "to": [4, 0, 10], "block": "c"})
    ops.append({"op": "walls", "from": [-4, 1, 4], "to": [4, 3, 10], "block": "w"})
    for x in (-4, 4):
        for z in (4, 10):
            fill((x, 0, z), (x, 3, z), "l")
    fill((0, 0, 4), (0, 1, 4), "a")
    for x in (-2, 2):
        fill((x, 1, 4), (x, 2, 4), "gl")
    for z in (6, 8):
        blk((-4, 2, z), "gl")
        blk((4, 2, z), "gl")
    for x, z in ((-3, 5), (3, 5), (-3, 9), (3, 9)):
        blk((x, 3, z), "gs")
    blk((-1, 2, 3), "tn")
    blk((1, 2, 3), "tn")
    for k, (z0, z1) in enumerate([(4, 10), (5, 9), (6, 8), (7, 7)]):
        for x in (-4, 4):
            fill((x, 4 + k, z0), (x, 4 + k, z1), "w")
    for k in range(4):
        fill((-5, 4 + k, 3 + k), (5, 4 + k, 3 + k), "sn")
        fill((-5, 4 + k, 11 - k), (5, 4 + k, 11 - k), "ss")
    fill((-5, 8, 7), (5, 8, 7), "r")
    # torches along the path
    for z in (-4, -10, -16, -22, -28):
        blk((-2, 0, z), "t")
        blk((2, 0, z), "t")
    # the hill: four grass terraces, top x 16..20, z -16..-12 (stand at y 4)
    for y, (x0, x1, z0, z1) in enumerate([(10, 26, -22, -6), (12, 24, -20, -8), (14, 22, -18, -10), (16, 20, -16, -12)]):
        fill((x0, y, z0), (x1, y, z1), "g")
    # trees (one on the hill's back corner)
    trees = [(-10, 9, 0), (9, 14, 0), (-15, -4, 0), (-8, 22, 0), (-20, -18, 0), (30, 4, 0), (27, -27, 0)]
    for x, z, y0 in trees:
        fill((x - 2, y0 + 3, z - 2), (x + 2, y0 + 4, z + 2), "lv")
        fill((x - 1, y0 + 5, z - 1), (x + 1, y0 + 6, z + 1), "lv")
        fill((x, y0, z), (x, y0 + 4, z), "l")
    rng = random.Random(11)
    hill = [(10, 26, -22, -6, 1), (12, 24, -20, -8, 2), (14, 22, -18, -10, 3), (16, 20, -16, -12, 4)]

    def top(x, z):
        h = 0
        for x0, x1, z0, z1, y in hill:
            if x0 <= x <= x1 and z0 <= z <= z1:
                h = y
        return h

    def keep_out(x, z):
        return ((-3 <= x <= 3) or (-5 <= x <= 5 and 3 <= z <= 11)
                or any(abs(x - tx) <= 1 and abs(z - tz) <= 1 for tx, tz, _ in trees)
                or (15 <= x <= 19 and -15 <= z <= -12))
    for _ in range(520):
        x, z = rng.randint(-30, 32), rng.randint(-32, 26)
        if not keep_out(x, z):
            blk((x, top(x, z), z), rng.choice(["sg", "sg", "sg", "po", "da", "po"]))
    return {
        "schemaVersion": "1.0.0", "kind": "VoxelSet", "id": SET, "theme": "village", "mcVersion": "any",
        "palette": pal, "ops": ops, "sky": {"preset": "night", "fogNear": 30, "fogFar": 95},
        "mobs": [
            {"id": "hero", "mob": "player", "variant": "wide/hero", "at": [0.5, 0, -14.5], "facing": 0, "action": "idle"},
            {"id": "love", "mob": "player", "variant": "wide/partner", "at": [0.5, 0, 2.5], "facing": 180, "action": "idle"},
        ],
        "props": [], "characters": [],
        "cameras": [{"id": "wide", "position": [22.0, 14.0, -26.0], "lookAt": [0.0, 2.0, 4.0], "fov": 50},
                    {"id": "hill", "position": [12.0, 5.2, -11.0], "lookAt": [17.0, 4.9, -14.0], "fov": 40}],
    }


def direction():
    still = lambda at, facing: [{"f": 0, "at": at, "facing": facing}]
    night = {"moon": [-1.0, 0.16, -0.2], "stars": 900}
    mist = {"y": 0.35, "n": 40, "opacity": 0.35, "color": "#9fb4d8"}
    HERO_TOP, LOVE_TOP = [17.3, 4, -14.1], [17.3, 4, -12.7]
    d = {}
    # S1: the night yard from high over the hill, drifting down onto the glowing cottage
    d["S1"] = {"cam": [{"f": 0, "pos": [24.0, 16.0, -30.0], "look": [0.0, 1.5, 4.0], "fov": 50},
                       {"f": 132, "pos": [17.0, 9.0, -23.0], "look": [0.0, 2.0, 4.0], "fov": 46, "ease": "inOut"}],
               "mobs": {"hero": still([0.5, 0, -14.5], 0), "love": still([0.5, 0, 2.5], 180)},
               "sky": night, "mist": mist}
    # S2: the hero walks the torch path to the door, a torch in hand; the partner waves
    to_hero = 180.0
    d["S2"] = {"cam": [{"f": 0, "pos": [1.5, 1.7, -21.5], "look": [0.5, 1.2, -8.0], "fov": 44},
                       {"f": 156, "pos": [2.9, 1.8, -6.6], "look": [0.1, 1.3, 2.5], "fov": 42, "ease": "inOut"}],
               "mobs": {"hero": [{"f": 0, "at": [0.5, 0, -14.5], "facing": 0}, {"f": 146, "at": [0.5, 0, 1.2], "facing": 0}],
                        "love": still([0.5, 0, 2.5], to_hero)},
               "held": {"hero": [{"f": 0, "item": "torch"}]},
               "acts": {"love": [{"f": 92, "kind": "wave", "len": 26}]},
               "sky": night, "mist": mist}
    # S3: side two-shot at the door: she calls the shots (point), he nods, then a hand on the heart
    d["S3"] = {"cam": [{"f": 0, "pos": [-7.5, 1.75, 1.9], "look": [0.5, 1.35, 1.9], "fov": 40},
                       {"f": 213, "pos": [-6.3, 1.7, 1.9], "look": [0.5, 1.35, 1.9], "fov": 38, "ease": "inOut"}],
               "mobs": {"hero": still([0.5, 0, 1.2], 0), "love": still([0.5, 0, 2.6], 180)},
               "held": {"hero": [{"f": 0, "item": None}]},
               "acts": {"love": [{"f": 8, "kind": "talk", "len": 30}, {"f": 44, "kind": "point", "target": [0.5, 1.5, 1.2], "len": 22}],
                        "hero": [{"f": 62, "kind": "nod"}, {"f": 104, "kind": "patChest", "len": 60}]},
               "sky": night}
    # S4: alone on the hill under the moon; a slow orbit, he looks up on the last word
    d["S4"] = {"cam": [{"f": 0, "pos": [12.2, 5.4, -10.8], "look": [17.3, 4.8, -14.1], "fov": 40},
                       {"f": 198, "pos": [12.8, 5.1, -17.2], "look": [17.3, 4.8, -14.1], "fov": 38, "ease": "inOut"}],
               "mobs": {"hero": still(HERO_TOP, 90), "love": [{"f": 0, "at": [0.5, 0, 2.5], "facing": 180, "hidden": True}]},
               "acts": {"hero": [{"f": 1, "kind": "sit", "len": 200}, {"f": 175, "kind": "lookUp", "len": 30}]},
               "sky": night, "mist": mist}
    # S5: she climbs up behind him and sits close; both turn to the moon
    d["S5"] = {"cam": [{"f": 0, "pos": [27.5, 6.8, -13.4], "look": [14.0, 5.2, -13.4], "fov": 46},
                       {"f": 270, "pos": [25.5, 6.4, -13.4], "look": [14.0, 5.1, -13.4], "fov": 44, "ease": "inOut"}],
               "mobs": {"hero": still(HERO_TOP, 90),
                        "love": [{"f": 0, "at": [20.4, 4, -12.7], "facing": 90}, {"f": 64, "at": LOVE_TOP, "facing": 90}]},
               "acts": {"hero": [{"f": 1, "kind": "sit", "len": 280}, {"f": 150, "kind": "lookUp", "len": 60}],
                        "love": [{"f": 78, "kind": "sit", "len": 200}, {"f": 160, "kind": "lookUp", "len": 60}]},
               "sky": night, "mist": mist}
    # S6: the camera rises away into the stars, the two small on the hill, the cottage glowing
    d["S6"] = {"cam": [{"f": 0, "pos": [25.5, 6.4, -13.4], "look": [14.0, 5.1, -13.4], "fov": 44},
                       {"f": 231, "pos": [35.0, 18.0, -13.4], "look": [8.0, 5.2, -13.0], "fov": 52, "ease": "inOut"}],
               "mobs": {"hero": still(HERO_TOP, 90), "love": still(LOVE_TOP, 90)},
               "acts": {"hero": [{"f": 1, "kind": "sit", "len": 240}], "love": [{"f": 1, "kind": "sit", "len": 240}]},
               "sky": night, "mist": mist}
    for sid, n in DISSOLVE.items():
        d[sid]["dissolve"] = n
    return {"shots": d}


def lyrics(words_path: Path):
    flat = [w for ln in json.loads(words_path.read_text(encoding="utf-8"))["lines"] for w in ln["words"]]
    if len(flat) != 56:
        raise SystemExit(f"expected 56 transcribed words, got {len(flat)}: re-check CARDS")
    for i, t in FIX.items():
        flat[i] = {**flat[i], "w": t}
    cards = []
    for a, b in CARDS:
        ws = flat[a:b + 1]
        cards.append({"start": ws[0]["s"], "end": ws[-1]["e"],
                      "words": [{"w": w["w"], "s": w["s"], "e": w["e"], "emph": w["w"].lower().strip(",.") in {e.strip(",") for e in EMPH}} for w in ws]})
    for i, c in enumerate(cards):  # a card holds until the next one comes in (max 1.2 s past its last word)
        nxt = cards[i + 1]["start"] if i + 1 < len(cards) else 40.0
        c["out"] = round(min(nxt - 0.05, c["end"] + 1.2), 2)
    return {"fps": FPS, "cards": cards, "shots": [{"id": s, "start": a, "end": b} for s, a, b in SHOTS], "dissolve": DISSOLVE}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--song", type=Path, required=True)
    ap.add_argument("--words", type=Path, required=True)
    args = ap.parse_args()
    r = subprocess.run([sys.executable, "scripts/mc_fx_textures.py"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    work = ROOT / "out/lyric-sets"
    work.mkdir(parents=True, exist_ok=True)
    v = work / f"{SET}.voxel.json"
    v.write_text(json.dumps(world(), indent=1), encoding="utf-8")
    r = subprocess.run(["node", "src/director/mc.ts", "mc-stage", str(v), "--out", str(STAGE / SET)], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        raise SystemExit(r.stderr)
    plan_shots = []
    for sid, s, e in SHOTS:
        act = "camera.dissolve" if sid in DISSOLVE else "camera.hold"
        plan_shots.append({"shotId": sid, "take": None, "startSec": s / FPS, "endSec": e / FPS, "startFrame": s, "endFrame": e,
                           "environmentId": SET, "charactersPresent": [], "narrationText": "",
                           "cameraDirectives": [{"id": f"c{sid}", "startFrame": s, "endFrame": e, "action": act, "anchor": None, "params": {}, "sourceRefs": []}],
                           "animationEvents": [], "continuityState": [], "skipped": []})
    plan = {"schemaVersion": "1.0.0", "kind": "AnimationPlan", "script": {"file": "", "sha256": ""}, "fps": FPS,
            "generatedBy": {"backend": "skill", "model": "lyric"}, "shots": plan_shots}
    SHORT.mkdir(parents=True, exist_ok=True)
    (SHORT / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    (SHORT / "direction.json").write_text(json.dumps(direction(), indent=1), encoding="utf-8")
    (SHORT / "lyrics.json").write_text(json.dumps(lyrics(args.words), indent=1), encoding="utf-8")
    # the clip starts mid-song: a short fade in, and a slow fade out under the last card
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(args.song), "-af", "afade=t=in:st=0:d=0.6,afade=t=out:st=37.5:d=2.5",
                    "-ar", "48000", str(SHORT / "voice.wav")], check=True)
    print(f"wrote {SHORT.relative_to(ROOT).as_posix()}/ plan.json, direction.json, lyrics.json, voice.wav (1200 frames = 40 s)")


if __name__ == "__main__":
    main()
