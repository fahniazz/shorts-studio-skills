"""Build the 40 s DREAM lyric short: floating islands under a pink-violet sky, 17 fast shots cut on the sung words,
props that build themselves on their lyric (a giant mug, a coffee pot that lifts the hero, islands she points into
being, a heart, a glass cage of secrets that shatters, stepping stones that appear under a run, flowers, a moon).

  python demo/build_dream.py --song <clip.wav> --words <words.json>
  npx remotion render src/index.ts DreamMc out/dream.mp4

Writes public/mc-preview/dream/ (the dream set, short/plan.json, direction.json, lyrics.json, voice.wav).
"""
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "public/mc-preview/dream"
SHORT = STAGE / "short"
FPS = 30
SET = "dream-isles"

# (id, start, end) in frames, cut on the words; "fx" is the cut style the overlay draws into this shot
SHOTS = [("D01", 0, 44, "fade"), ("D02", 44, 112, "flash"), ("D03", 112, 138, "zoom"), ("D04", 138, 200, "whip"),
         ("D05", 200, 290, "flash"), ("D06", 290, 330, "whip"), ("D07", 330, 362, "zoom"), ("D08", 362, 420, "flash"),
         ("D09", 420, 501, "zoom"), ("D10", 501, 600, "dark"), ("D11", 600, 655, "flash"), ("D12", 655, 699, "zoom"),
         ("D13", 699, 790, "flash"), ("D14", 790, 860, "whip"), ("D15", 860, 968, "flash"), ("D16", 968, 1088, "bloom"),
         ("D17", 1088, 1200, "bloom")]

CARDS = [(0, 5), (6, 11), (12, 16), (17, 21), (22, 28), (29, 35), (36, 41), (42, 45), (46, 49), (50, 52), (53, 55)]
FIX = {4: "coffee", 5: "hot,", 11: "pot", 21: "yours"}


# ------------------------------------------------------------------ world
class W:
    def __init__(self):
        self.ops = []

    def fill(self, a, b, k):
        self.ops.append({"op": "fill", "from": list(a), "to": list(b), "block": k})

    def blk(self, a, k):
        self.ops.append({"op": "block", "at": list(a), "block": k})

    def island(self, cx, cy, cz, r, depth=None, flowers=0, seed=0, avoid=()):
        depth = depth or max(3, int(r * 0.9))
        rng = random.Random(seed)
        tops = []
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                d = math.hypot(x - cx, z - cz)
                if d > r + 0.3:
                    continue
                k = 1 - d / (r + 0.5)
                dd = max(1, int(round(depth * k + rng.uniform(-0.6, 0.6))))
                self.blk((x, cy, z), "g")
                if dd >= 2:
                    self.fill((x, cy - min(2, dd - 1), z), (x, cy - 1, z), "d")
                if dd >= 3:
                    self.fill((x, cy - dd, z), (x, cy - 3, z), "s")
                tops.append((x, z))
        for _ in range(flowers):
            x, z = rng.choice(tops)
            if not any(a[0] <= x <= a[1] and a[2] <= z <= a[3] for a in avoid):
                self.blk((x, cy + 1, z), rng.choice(["sg", "sg", "po", "da", "po"]))
        return tops

    def tree(self, x, y, z):
        self.fill((x - 2, y + 3, z - 2), (x + 2, y + 4, z + 2), "lv")
        self.fill((x - 1, y + 5, z - 1), (x + 1, y + 6, z + 1), "lv")
        self.fill((x, y, z), (x, y + 4, z), "l")


def disc(cx, cz, r):
    return [(x, z) for x in range(cx - int(r) - 1, cx + int(r) + 2) for z in range(cz - int(r) - 1, cz + int(r) + 2) if math.hypot(x - cx, z - cz) <= r]


HEART = ["..XXX...XXX..", ".XXXXX.XXXXX.", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", ".XXXXXXXXXXX.",
         "..XXXXXXXXX..", "...XXXXXXX...", "....XXXXX....", ".....XXX.....", "......X......"]


def build():
    w = W()
    E = {}  # element name -> cells (built by a wave in its shot, hidden before it)
    # A: the coffee island and the giant mug (0, 0, 0)
    w.island(0, 0, 0, 8, flowers=26, seed=1, avoid=[(-4, 4, -2, 6)])
    mug = []
    for y in range(2, 8):
        for x, z in disc(0, 2, 3.4):
            d = math.hypot(x, z - 2)
            if y == 2 or d >= 2.0:
                mug.append((x, y, z, "wc"))
            elif 3 <= y <= 6:
                mug.append((x, y, z, "bc"))
    for x, y in ((4, 3), (5, 3), (5, 4), (5, 5), (5, 6), (4, 6)):
        mug.append((x, y, 2, "wc"))
    mug.sort(key=lambda c: (c[1], math.atan2(c[2] - 2, c[0])))
    for x, y, z, k in mug:
        w.blk((x, y, z), k)
    E["mug"] = [c[:3] for c in mug]
    # B: the coffee pot island (28, 6, 0); the pot builds layer by layer under the hero
    w.island(28, 6, 0, 5, flowers=10, seed=2, avoid=[(25, 31, -3, 3)])
    pot = []
    for k, y in enumerate(range(8, 15)):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) == 2 and abs(dz) == 2:
                    continue
                pot.append((28 + dx, y, dz, "bk" if y == 14 else "lg"))
    pot += [(31, 11, 0, "lg"), (32, 12, 0, "lg"), (33, 13, 0, "lg"), (25, 9, 0, "bk"), (24, 10, 0, "bk"), (24, 11, 0, "bk"),
            (24, 12, 0, "bk"), (25, 13, 0, "bk")]
    for x, y, z, k in pot:
        w.blk((x, y, z), k)
    E["pot"] = [c[:3] for c in pot]
    # C: her island (-4, 3, 34) and the islands she calls into being
    w.island(-4, 3, 34, 5, flowers=12, seed=3, avoid=[(-6, -2, 32, 36)])
    called = []
    for i, (cx, cy, cz, r) in enumerate([(-10, 10, 54, 3), (-2, 15, 62, 3), (-12, 20, 70, 3)]):
        before = len(w.ops)
        tops = w.island(cx, cy, cz, r, flowers=4, seed=30 + i)
        cells = []
        for op in w.ops[before:]:
            if op["op"] == "block":
                cells.append(tuple(op["at"]))
            else:
                (x0, y0, z0), (x1, y1, z1) = op["from"], op["to"]
                cells += [(x0, y, z0) for y in range(y0, y1 + 1)]
        called.append(sorted(cells, key=lambda c: (-c[1], c[0], c[2])))
        E[f"called{i}"] = called[-1]
    # D: the heart island (-30, 5, 4) and the heart in the plane z = 8
    w.island(-30, 5, 4, 6, flowers=14, seed=4, avoid=[(-33, -27, 1, 6)])
    heart = []
    for row, line in enumerate(HEART):
        for col, ch in enumerate(line):
            if ch == "X":
                x, y = -36 + col, 17 - row
                hi = (row <= 3 and col in (2, 3, 8, 9) and row >= 1)
                heart.append((x, y, 8, "pw" if hi else "rw"))
    heart.sort(key=lambda c: (c[1], abs(c[0] + 30)))
    for x, y, z, k in heart:
        w.blk((x, y, z), k)
    E["heart"] = [c[:3] for c in heart]
    # E: the secrets island (2, 14, -36): a glass cage around a small red heart
    w.island(2, 14, -36, 4, flowers=4, seed=5, avoid=[(0, 4, -38, -33)])
    cage = [(x, y, z) for x in range(1, 4) for y in range(15, 18) for z in range(-38, -35) if (x, y, z) != (2, 16, -37)]
    for c in cage:
        w.blk(c, "gl")
    w.blk((2, 16, -37), "rw")
    E["cage"] = cage
    # F: stepping stones (appear under the run) from A toward G at z -10..-9
    stones = []
    for x in range(4, 34):
        for z in (-10, -9):
            stones.append((x, 0, z))
            w.blk((x, 0, z), "g")
    E["stones"] = stones
    # G: the meeting island (40, 0, -10) whose flowers bloom, and the moon (40, 16, -22) with a flat top at y 21
    w.island(40, 0, -10, 6, seed=6)
    rng = random.Random(7)
    bloom = []
    for x, z in disc(40, -10, 5.6):
        if rng.random() < 0.42 and not (37 <= x <= 42 and -11 <= z <= -9):
            bloom.append((x, 1, z))
            w.blk((x, 1, z), rng.choice(["po", "da", "po", "sg"]))
    bloom.sort(key=lambda c: math.hypot(c[0] - 41, c[2] + 10))
    E["bloom"] = bloom
    for x in range(33, 48):
        for y in range(9, 22):
            for z in range(-29, -14):
                if math.sqrt((x - 40) ** 2 + (y - 16) ** 2 + (z + 22) ** 2) <= 6.5:
                    w.blk((x, y, z), "ml")
    # dream dressing: little far islands with trees, purple crystals, pink clouds of wool
    rng = random.Random(9)
    zones = [(0, 0, 0, 12), (28, 8, 0, 12), (-4, 4, 34, 10), (-30, 8, 4, 12), (2, 14, -36, 8), (40, 10, -16, 14),
             (-14, 10, 54, 6), (5, 15, 60, 6), (-6, 21, 70, 6), (20, 0, -10, 6)]
    placed = 0
    while placed < 16:
        cx, cy, cz = rng.randint(-60, 70), rng.randint(-6, 26), rng.randint(-60, 80)
        if any(math.dist((cx, cy, cz), (a, b, c)) < r + 9 for a, b, c, r in zones):
            continue
        r = rng.randint(2, 4)
        w.island(cx, cy, cz, r, flowers=3, seed=100 + placed)
        if rng.random() < 0.6:
            w.tree(cx, cy + 1, cz)
        else:
            h = rng.randint(3, 6)
            w.fill((cx, cy + 1, cz), (cx, cy + h, cz), "pu")
            w.blk((cx + 1, cy + 1, cz), "pu")
        zones.append((cx, cy, cz, r))
        placed += 1
    w.tree(-5, 1, -4)
    w.tree(-34, 6, 1)
    pal = {"g": "grass_block", "d": "dirt", "s": "stone", "l": "oak_log", "lv": "oak_leaves", "sg": "short_grass",
           "po": "poppy", "da": "dandelion", "gl": "glass", "wc": "white_concrete", "bc": "brown_concrete",
           "lg": "light_gray_concrete", "bk": "black_concrete", "rw": "red_wool", "pw": "pink_wool", "pu": "purple_wool",
           "ml": "sea_lantern"}
    s = {"schemaVersion": "1.0.0", "kind": "VoxelSet", "id": SET, "theme": "village", "mcVersion": "any",
         "palette": pal, "ops": w.ops,
         "sky": {"preset": "sunset", "skyColor": "#9a7fd8", "fogColor": "#f2b8da", "fogNear": 70, "fogFar": 240},
         "mobs": [{"id": "hero", "mob": "player", "variant": "wide/hero", "at": [-3.5, 1, -3.5], "facing": 180, "action": "idle"},
                  {"id": "love", "mob": "player", "variant": "wide/partner", "at": [41.5, 1, -9.5], "facing": 90, "action": "idle"}],
         "props": [], "characters": [],
         "cameras": [{"id": "wide", "position": [0.0, 40.0, -40.0], "lookAt": [0.0, 2.0, 0.0], "fov": 60}]}
    return s, E


# ------------------------------------------------------------------ direction
def direction(E):
    HIDE = [0, -40, 0]
    d = {}

    def mob(at, facing, f=0, **kw):
        return {"f": f, "at": at, "facing": facing, **kw}

    hid = lambda: [mob(HIDE, 0, hidden=True)]
    dream = [[0, 0.16]]
    cam = lambda f, pos, look, fov=48, ease="inOut": {"f": f, "pos": pos, "look": look, "fov": fov, "ease": ease}

    d["D01"] = {"cam": [cam(0, [6, 42, -44], [0, 3, 1], 62), cam(44, [7, 7, -13], [0, 3, 2], 50, "cubicOut")],
                "mobs": {"hero": hid(), "love": hid()}}
    d["D02"] = {"cam": [cam(0, [-2.8, 2.2, -11.0], [-3.5, 1.3, -3.5], 44), cam(68, [-2.5, 2.1, -9.6], [-3.4, 1.35, -3.5], 42)],
                "mobs": {"hero": [mob([-3.5, 1, -3.5], 180)], "love": hid()},
                "acts": {"hero": [{"f": 26, "kind": "lookUp", "len": 40}]}}
    d["D03"] = {"cam": [cam(0, [9, 5.5, -13], [0, 3.6, 2], 54, "expoOut"), cam(10, [8.2, 5.6, -11.5], [0, 3.6, 2], 40, "expoOut"),
                        cam(26, [7.6, 5.8, -10.6], [0, 3.8, 2], 38)],
                "mobs": {"hero": [mob([-3.5, 1, -3.5], 0)], "love": hid()},
                "waves": [{"cells": E["mug"], "f0": 0, "f1": 13, "style": "pop", "motes": 3}],
                "bursts": [{"f": 15, "at": [0, 7.2, 2], "colors": ["#fff1d6", "#f7c38a", "#8a5530"], "n": 26, "speed": 7, "size": 0.22}],
                "whip": [{"f": 19, "len": 7, "dir": "h", "amt": 1}]}
    # D04: the pot builds under him, lifting him one layer per beat
    layer_f = [4 + 7 * k for k in range(7)]
    lift = [mob([28.5, 7, 0.5], 180), mob([28.5, 8.6, 0.5], 180, f=layer_f[0] - 1)] + [mob([28.5, 9 + k, 0.5], 180, f=layer_f[k] + 1) for k in range(7)]
    potw = [[x, y, z, layer_f[min(6, max(0, y - 8))]] for x, y, z in E["pot"]]
    d["D04"] = {"cam": [cam(0, [28.5, 10.0, -10], [28.5, 9.5, 0.5], 50), cam(62, [28.5, 17.5, -11.5], [28.5, 14.2, 0.5], 50)],
                "mobs": {"hero": lift, "love": hid()},
                "waves": [{"cells": potw, "f0": 0, "f1": 50, "style": "pop", "motes": 2}]}
    d["D05"] = {"cam": [cam(0, [35, 17.5, -7], [28.5, 15.8, 0.5], 46), cam(90, [22, 19.5, -6.5], [28.5, 15.6, 0.5], 48)],
                "mobs": {"hero": [mob([28.5, 15, 0.5], 180), mob([28.5, 15, 0.5], 225, f=40)], "love": hid()},
                "acts": {"hero": [{"f": 8, "kind": "armsUp", "len": 50}]},
                "bursts": [{"f": 26, "at": [33.5, 14.2, 0.5], "colors": ["#ffffff", "#ffe9f4", "#fff6d8"], "n": 18, "speed": 4, "size": 0.2},
                           {"f": 54, "at": [33.5, 14.2, 0.5], "colors": ["#ffffff", "#ffe9f4", "#fff6d8"], "n": 18, "speed": 4, "size": 0.2}],
                "glints": [{"actor": "hero", "f": 12, "mode": "joy"}],
                "whip": [{"f": 82, "len": 8, "dir": "h", "amt": 1}]}
    d["D06"] = {"cam": [cam(0, [-4.2, 5.5, 28.6], [-4.5, 5.0, 33.5], 44), cam(40, [-4.3, 5.5, 29.3], [-4.5, 5.05, 33.5], 42)],
                "mobs": {"love": [mob([-4.5, 4, 33.5], 180)], "hero": hid()},
                "acts": {"love": [{"f": 2, "kind": "talk", "len": 30}]}}
    called_f = [(4, 11), (14, 21)]
    d["D07"] = {"cam": [cam(0, [-3.8, 5.4, 28.4], [-8.1, 9.0, 53.6], 56, "expoOut"), cam(8, [-3.8, 5.45, 28.8], [-8.1, 9.5, 53.6], 50, "expoOut"),
                        cam(32, [-3.8, 5.5, 29.0], [-7.5, 11, 56], 50)],
                "mobs": {"love": [mob([-4.5, 4, 33.5], 0)], "hero": hid()},
                "acts": {"love": [{"f": 1, "kind": "point", "target": [-10, 11, 54], "len": 24}]},
                "waves": [{"cells": E["called0"], "f0": called_f[0][0], "f1": called_f[0][1], "style": "pop", "motes": 1, "dust": False},
                          {"cells": E["called1"], "f0": called_f[1][0], "f1": called_f[1][1], "style": "pop", "motes": 1, "dust": False},
                          {"cells": E["called2"], "f0": 24, "f1": 30, "style": "pop", "motes": 1, "dust": False}],
                "bursts": [{"f": 12, "at": [-10, 11.5, 54], "colors": ["#ff7eb6", "#ffd36e", "#ffffff"], "n": 30, "speed": 8, "size": 0.35},
                           {"f": 22, "at": [-2, 16.5, 62], "colors": ["#9b5de5", "#ffd36e", "#ffffff"], "n": 30, "speed": 8, "size": 0.35}]}
    d["D08"] = {"cam": [cam(0, [-29.5, 8.0, -8.5], [-29.5, 9.2, 6], 52), cam(58, [-29.5, 7.8, -6.5], [-29.5, 9.0, 6], 50)],
                "mobs": {"hero": [mob([-29.5, 6, 3.5], 180)], "love": hid()},
                "waves": [{"cells": E["heart"], "f0": 2, "f1": 52, "style": "pop", "motes": 2}]}
    d["D09"] = {"cam": [cam(0, [-29.5, 7.4, -3.6], [-29.5, 8.4, 5], 48, "expoOut"), cam(81, [-29.5, 11.0, -16], [-29.5, 9.2, 6], 52)],
                "mobs": {"hero": [mob([-29.5, 6, 3.5], 180)], "love": hid()},
                "acts": {"hero": [{"f": 4, "kind": "patChest", "len": 64}]},
                "outlines": [{"from": [-36, 7, 8], "to": [-24, 17, 8], "color": "#ff7eb6", "f": 2, "width": 0.08}],
                "bursts": [{"f": 3, "at": [-30, 11, 7.4], "colors": ["#ff4d6d", "#ff9ec4", "#ffffff"], "n": 40, "speed": 9, "size": 0.3}],
                "glints": [{"actor": "hero", "f": 8, "mode": "joy"}]}
    cage_box = {"from": [1, 15, -38], "to": [3, 17, -36]}
    d["D10"] = {"cam": [cam(0, [12.5, 17.4, -34.6], [2.3, 15.8, -35.4], 46), cam(99, [10.0, 17.0, -34.8], [2.3, 15.8, -35.4], 44)],
                "mobs": {"hero": [mob([2.5, 15, -34.4], 180)], "love": hid()},
                "acts": {"hero": [{"f": 6, "kind": "kneel", "len": 160}]},
                "veil": [[0, 0.0], [20, 0.38], [99, 0.42]],
                "outlines": [{**cage_box, "color": "#c08bff", "f": 24, "width": 0.06}]}
    d["D11"] = {"cam": [cam(0, [7.8, 16.6, -31.0], [2.2, 15.9, -35.6], 44, "expoOut"), cam(55, [7.6, 16.5, -31.2], [2.2, 15.9, -35.4], 42)],
                "mobs": {"hero": [mob([2.5, 15, -34.4], 180)], "love": hid()},
                "acts": {"hero": [{"f": 0, "kind": "kneel", "len": 120}]},
                "veil": [[0, 0.42], [55, 0.3]],
                "outlines": [{**cage_box, "color": "#ff7eb6", "f": 0, "width": 0.07}]}
    d["D12"] = {"cam": [cam(0, [12.5, 19.0, -30.0], [2.2, 16.0, -35.6], 50, "expoOut"), cam(44, [13.5, 20.5, -28.5], [2.2, 16.3, -35.6], 54)],
                "mobs": {"hero": [mob([2.5, 15, -34.4], 180)], "love": hid()},
                "acts": {"hero": [{"f": 0, "kind": "kneel", "len": 10}, {"f": 14, "kind": "lookUp", "len": 30}]},
                "shatter": [{"f": 5, "cells": [list(c) for c in E["cage"]], "origin": [2, 16, -37], "power": 9, "up": 5, "split": 2, "life": 30}],
                "bursts": [{"f": 5, "at": [2, 16, -37], "colors": ["#ff4d6d", "#ff9ec4", "#ffd36e", "#ffffff"], "n": 60, "speed": 11, "size": 0.3}],
                "beams": [{"from": [2, 40, -37], "to": [2, 15, -37], "width": 1.2, "spread": 2.2, "color": "#ffc2e2", "opacity": 0.5,
                           "keys": [[0, 0], [6, 1], [44, 0.7]]}]}
    # D13: the run; each stone pops in just before his foot
    run = [mob([6.5, 1, -9.5], -90)]
    xs, f_end = (6.5, 34.5), 91
    for f in range(10, f_end + 1, 10):
        run.append(mob([xs[0] + (xs[1] - xs[0]) * f / f_end, 1, -9.5], -90, f=f, ease="linear"))
    stone_w = [[x, y, z, max(0, int((x - 6.5) / (xs[1] - xs[0]) * f_end) - 8)] for x, y, z in E["stones"]]
    track = [cam(f, [xs[0] + (xs[1] - xs[0]) * f / f_end, 3.0, -18.5], [xs[0] + (xs[1] - xs[0]) * f / f_end + 0.5, 1.4, -9.5], 46, "linear")
             for f in range(0, f_end + 1, 13)]
    d["D13"] = {"cam": track, "mobs": {"hero": run, "love": [mob([41.5, 1, -9.5], 90)]},
                "waves": [{"cells": stone_w, "f0": 0, "f1": 90, "style": "pop", "motes": 2}]}
    d["D14"] = {"cam": [cam(0, [37.0, 2.6, -14.8], [41.5, 2.2, -9.5], 44), cam(70, [37.6, 2.5, -14.0], [40.5, 2.0, -9.5], 42)],
                "mobs": {"love": [mob([41.5, 1, -9.5], 90)],
                         "hero": [mob([34.5, 1, -9.5], -90), mob([38.6, 1, -9.5], -90, f=22, ease="cubicOut")]},
                "acts": {"love": [{"f": 6, "kind": "wave", "len": 22}]},
                "waves": [{"cells": E["bloom"], "f0": 0, "f1": 40, "style": "pop", "motes": 1, "dust": False}]}
    orbit = []
    for i, f in enumerate(range(0, 109, 12)):
        a = math.radians(-24 + 48 * f / 108)
        orbit.append(cam(f, [40 + 9.5 * math.sin(a), 3.0, -9.5 - 9.5 * math.cos(a)], [40, 2.0, -9.5], 46, "linear"))
    d["D15"] = {"cam": orbit, "mobs": {"love": [mob([41.4, 1, -9.5], 90)], "hero": [mob([38.6, 1, -9.5], -90)]},
                "acts": {"hero": [{"f": 30, "kind": "patChest", "len": 50}], "love": [{"f": 36, "kind": "nod"}]},
                "bursts": [{"f": 40, "at": [40, 5, -9.5], "colors": ["#ff7eb6", "#ffd36e", "#9b5de5", "#7ee0ff"], "n": 60, "speed": 10, "size": 0.32},
                           {"f": 72, "at": [37, 6, -6], "colors": ["#ff7eb6", "#ffffff"], "n": 30, "speed": 8, "size": 0.28}],
                "glints": [{"actor": "hero", "f": 42, "mode": "joy"}, {"actor": "love", "f": 46, "mode": "joy"}]}
    SIT_H, SIT_L = [39.4, 22, -20.6], [40.8, 22, -20.6]
    d["D16"] = {"cam": [cam(0, [37.2, 23.3, -14.6], [40.1, 22.9, -20.6], 46), cam(120, [43.6, 23.6, -14.8], [40.1, 22.9, -20.6], 46)],
                "mobs": {"hero": [mob(SIT_H, 0)], "love": [mob(SIT_L, 0)]},
                "acts": {"hero": [{"f": 1, "kind": "sit", "len": 240}], "love": [{"f": 1, "kind": "sit", "len": 240}]},
                "bursts": [{"f": 20, "at": [36, 27, -18], "colors": ["#ff7eb6", "#ffd36e", "#ffffff"], "n": 40, "speed": 8, "size": 0.3},
                           {"f": 60, "at": [45, 28, -19], "colors": ["#9b5de5", "#7ee0ff", "#ffffff"], "n": 40, "speed": 8, "size": 0.3},
                           {"f": 96, "at": [40, 29, -17], "colors": ["#ff7eb6", "#ffd36e", "#9b5de5"], "n": 50, "speed": 9, "size": 0.3}]}
    d["D17"] = {"cam": [cam(0, [40.1, 23.6, -15.2], [40.1, 22.8, -20.6], 46), cam(112, [52, 46, 22], [40, 21, -18], 56)],
                "mobs": {"hero": [mob(SIT_H, 0)], "love": [mob(SIT_L, 0)]},
                "acts": {"hero": [{"f": 1, "kind": "sit", "len": 240}], "love": [{"f": 1, "kind": "sit", "len": 240}]},
                "waves": [{"cells": [list(c) for c in E["cage"]], "from": "base", "to": "air", "f0": 0, "f1": 0, "style": "cut"}],
                "bursts": [{"f": 16, "at": [40, 28, -18], "colors": ["#ff7eb6", "#ffd36e", "#ffffff", "#9b5de5"], "n": 70, "speed": 10, "size": 0.35}]}
    # a whole-video dream grade; and every element stays unbuilt (air) until the shot that builds it
    built = {"mug": "D03", "pot": "D04", "called0": "D07", "called1": "D07", "called2": "D07", "heart": "D08", "stones": "D13", "bloom": "D14"}
    order = [s[0] for s in SHOTS]
    for sid in order:
        d[sid].setdefault("dream", dream)
        for name, at in built.items():
            if order.index(sid) < order.index(at):
                d[sid].setdefault("waves", []).append({"cells": [list(c) for c in E[name]], "f0": 9000, "f1": 9001, "style": "cut"})
    return {"shots": d}


def lyrics(words_path: Path):
    flat = [w for ln in json.loads(words_path.read_text(encoding="utf-8"))["lines"] for w in ln["words"]]
    if len(flat) != 56:
        raise SystemExit(f"expected 56 transcribed words, got {len(flat)}")
    for i, t in FIX.items():
        flat[i] = {**flat[i], "w": t}
    cards = []
    for a, b in CARDS:
        ws = flat[a:b + 1]
        cards.append({"start": ws[0]["s"], "end": ws[-1]["e"], "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in ws]})
    for i, c in enumerate(cards):
        nxt = cards[i + 1]["start"] if i + 1 < len(cards) else 40.0
        c["out"] = round(min(nxt - 0.05, c["end"] + 1.0), 2)
    return {"fps": FPS, "cards": cards, "shots": [{"id": s, "start": a, "end": b, "fx": fx} for s, a, b, fx in SHOTS]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--song", type=Path, required=True)
    ap.add_argument("--words", type=Path, required=True)
    args = ap.parse_args()
    r = subprocess.run([sys.executable, "scripts/mc_fx_textures.py"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    s, E = build()
    work = ROOT / "out/dream-sets"
    work.mkdir(parents=True, exist_ok=True)
    v = work / f"{SET}.voxel.json"
    v.write_text(json.dumps(s), encoding="utf-8")
    r = subprocess.run(["node", "src/director/mc.ts", "mc-stage", str(v), "--out", str(STAGE / SET)], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        raise SystemExit(r.stderr)
    plan_shots = [{"shotId": sid, "take": None, "startSec": a / FPS, "endSec": b / FPS, "startFrame": a, "endFrame": b,
                   "environmentId": SET, "charactersPresent": [], "narrationText": "",
                   "cameraDirectives": [{"id": f"c{sid}", "startFrame": a, "endFrame": b, "action": "camera.hold", "anchor": None, "params": {}, "sourceRefs": []}],
                   "animationEvents": [], "continuityState": [], "skipped": []} for sid, a, b, _ in SHOTS]
    plan = {"schemaVersion": "1.0.0", "kind": "AnimationPlan", "script": {"file": "", "sha256": ""}, "fps": FPS,
            "generatedBy": {"backend": "skill", "model": "dream"}, "shots": plan_shots}
    SHORT.mkdir(parents=True, exist_ok=True)
    (SHORT / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    (SHORT / "direction.json").write_text(json.dumps(direction(E)), encoding="utf-8")
    (SHORT / "lyrics.json").write_text(json.dumps(lyrics(args.words), indent=1), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(args.song), "-af", "afade=t=in:st=0:d=0.4,afade=t=out:st=37.8:d=2.2",
                    "-ar", "48000", str(SHORT / "voice.wav")], check=True)
    print(f"wrote {SHORT.relative_to(ROOT).as_posix()}/ plan.json, direction.json, lyrics.json, voice.wav ({SHOTS[-1][2]} frames)")


if __name__ == "__main__":
    main()
