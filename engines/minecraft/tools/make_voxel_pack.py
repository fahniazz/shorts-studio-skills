"""Generate an ORIGINAL voxel texture pack (own pixel art, no game files) laid out like a client jar, so the
engine's tools/mc_extract.py can read it with --jar <this pack folder>. For when you have no Minecraft Java install:
the look is blocky, not the game's.

  python tools/make_voxel_pack.py                        (writes voxel-pack/, git-ignored)
  python tools/mc_extract.py --jar voxel-pack --version voxel-original

Covers what demo/build_demo10.py, build_lyric.py and build_dream.py use: grass, dirt, path, cobblestone, planks,
logs, leaves, glass, stairs, flowers, torches, glowstone, concrete, wool, stone, a moon block, two player skins
("hero", "partner") and a villager skin.
"""
import argparse
import json
import random
from pathlib import Path

from PIL import Image

NS = "assets/minecraft"


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (c[3],)


def noise(size, cols, seed, weights=None):
    rng = random.Random(seed)
    im = Image.new("RGBA", (size, size))
    for y in range(size):
        for x in range(size):
            im.putpixel((x, y), hexrgb(rng.choices(cols, weights)[0]))
    return im


# ------------------------------------------------------------------ blocks
GRASS = ["#5f9e35", "#6bb03c", "#579330", "#74b845", "#4f8a2b"]
DIRT = ["#8a5a3b", "#7a4f33", "#966644", "#6b4429", "#a0704b"]
PATH = ["#b5975f", "#a88a55", "#c2a56c", "#9b7e4b"]


def grass_top():
    return noise(16, GRASS, 1, [3, 3, 2, 2, 1])


def dirt():
    return noise(16, DIRT, 2, [4, 3, 2, 1, 1])


def grass_side():
    im = dirt()
    rng = random.Random(3)
    for x in range(16):
        depth = rng.choice([2, 3, 3, 4, 5])
        for y in range(depth):
            im.putpixel((x, y), hexrgb(rng.choice(GRASS)))
    return im


def path_top():
    return noise(16, PATH, 4, [3, 3, 2, 1])


def path_side():
    im = dirt()
    rng = random.Random(5)
    for x in range(16):
        im.putpixel((x, 0), (0, 0, 0, 0))  # the path model is 15 px tall (uv from row 1)
        for y in range(1, 3):
            im.putpixel((x, y), hexrgb(rng.choice(PATH)))
    return im


def cobble():
    rng = random.Random(6)
    seeds = [(rng.randrange(16), rng.randrange(16)) for _ in range(11)]
    tones = [rng.choice(["#8d8d8d", "#7f7f7f", "#9c9c9c", "#747474", "#a6a6a6"]) for _ in seeds]
    im = Image.new("RGBA", (16, 16))
    owner = {}
    for y in range(16):
        for x in range(16):
            d = sorted(((min(abs(x - sx), 16 - abs(x - sx)) ** 2 + min(abs(y - sy), 16 - abs(y - sy)) ** 2, i)
                        for i, (sx, sy) in enumerate(seeds)))
            owner[x, y] = d[0][1]
            edge = d[1][0] - d[0][0] <= 3
            c = hexrgb(tones[d[0][1]])
            c = shade(c, rng.uniform(0.92, 1.08))
            im.putpixel((x, y), shade(c, 0.55) if edge else c)
    return im


def planks(base, seed):
    rng = random.Random(seed)
    b = hexrgb(base)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        row = y // 4
        seam_x = (row * 7 + 3) % 16
        for x in range(16):
            c = shade(b, rng.uniform(0.9, 1.06) * (0.97 if row % 2 else 1.0))
            if y % 4 == 3:
                c = shade(b, 0.62)
            elif x == seam_x:
                c = shade(b, 0.7)
            elif rng.random() < 0.06:
                c = shade(b, 0.82)
            im.putpixel((x, y), c)
    return im


def log_side():
    rng = random.Random(8)
    im = Image.new("RGBA", (16, 16))
    cols = [rng.choice([0.75, 0.9, 1.0, 1.0, 0.82]) for _ in range(16)]
    for y in range(16):
        for x in range(16):
            f = cols[x] * rng.uniform(0.92, 1.05)
            if rng.random() < 0.05:
                f *= 0.7
            im.putpixel((x, y), shade(hexrgb("#6e5233"), f))
    return im


def log_top():
    im = Image.new("RGBA", (16, 16))
    rng = random.Random(9)
    for y in range(16):
        for x in range(16):
            r = max(abs(x - 7.5), abs(y - 7.5))
            if r > 6.5:
                c = shade(hexrgb("#6e5233"), rng.uniform(0.8, 1.0))
            else:
                ring = int(r) % 2
                c = shade(hexrgb("#b8925a"), (0.85 if ring else 1.0) * rng.uniform(0.95, 1.04))
            im.putpixel((x, y), c)
    return im


def leaves():
    rng = random.Random(10)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            if rng.random() < 0.13:
                im.putpixel((x, y), (0, 0, 0, 0))
            else:
                im.putpixel((x, y), hexrgb(rng.choice(["#3f7a26", "#4a8a2d", "#356b20", "#5a9c38", "#2e5e1c"])))
    return im


def glass():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    frame = hexrgb("#dfeff4")
    for i in range(16):
        for p in ((i, 0), (i, 15), (0, i), (15, i)):
            im.putpixel(p, frame)
    for p in ((3, 3), (4, 4), (4, 3), (11, 9), (12, 10), (10, 9)):
        im.putpixel(p, hexrgb("#ffffff"))
    return im


def sprite(draw):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw(im)
    return im


def short_grass(im):
    rng = random.Random(11)
    for x in range(1, 15, 2):
        h = rng.randint(6, 13)
        lean = rng.choice([-1, 0, 1])
        for k in range(h):
            xx = min(15, max(0, x + (lean if k > h // 2 else 0)))
            im.putpixel((xx, 15 - k), hexrgb(rng.choice(["#5a9e34", "#6cb140", "#4c8a2a"])))


def flower(petal, centre, seed):
    def d(im):
        for y in range(8, 16):
            im.putpixel((7, y), hexrgb("#3f8a2a"))
        for p in ((6, 12), (5, 11), (8, 13), (9, 12)):
            im.putpixel(p, hexrgb("#4f9e33"))
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1), (0, -2), (-2, 0), (2, 0)):
            im.putpixel((7 + dx, 5 + dy), hexrgb(petal) if (dx, dy) != (0, 0) else hexrgb(centre))
        im.putpixel((7, 5), hexrgb(centre))
    return d


def torch(im):
    for y in range(8, 16):
        im.putpixel((7, y), hexrgb("#7a5a32"))
        im.putpixel((8, y), hexrgb("#5e4426"))
    for p, c in (((7, 6), "#fff4a0"), ((8, 6), "#ffd23f"), ((7, 7), "#ffb02e"), ((8, 7), "#ff8a1c")):
        im.putpixel(p, hexrgb(c))


# ------------------------------------------------------------------ mob skins (Java box UV layout)
def box(im, u, v, w, h, d, front=None, back=None, side=None, top=None, bottom=None):
    """paint one texOffs(u, v) + addBox(w, h, d) unwrap; each arg is fn(x, y) -> rgba for that face"""
    faces = {
        "top": (u + d, v, w, d, top), "bottom": (u + d + w, v, w, d, bottom),
        "right": (u, v + d, d, h, side), "front": (u + d, v + d, w, h, front),
        "left": (u + d + w, v + d, d, h, side), "back": (u + 2 * d + w, v + d, w, h, back),
    }
    for fx, fy, fw, fh, fn in faces.values():
        if fn is None:
            continue
        for y in range(fh):
            for x in range(fw):
                im.putpixel((fx + x, fy + y), fn(x, y))


def flat(col, seed, jitter=0.06):
    rng = random.Random(seed)
    c = hexrgb(col)
    return lambda x, y: shade(c, 1 + rng.uniform(-jitter, jitter))


def hero_skin():
    """an original adventurer: brown hair, green hoodie with a yellow stripe, charcoal trousers, dark boots"""
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    skin, hair = flat("#e0ac7e", 20, 0.03), flat("#5a3a1e", 21)
    hood, pants, boot = flat("#2f8f5b", 22), flat("#3b3f4a", 23), flat("#2a1d14", 24)

    def face(x, y):
        if y <= 1 or (y == 2 and x in (0, 7)):
            return hair(x, y)
        if y == 4 and x in (1, 2, 5, 6):
            return hexrgb("#ffffff") if x in (1, 6) else hexrgb("#2b5fa8")
        if y == 3 and x in (1, 2, 5, 6):
            return hexrgb("#4a2f18")
        if (y == 6 and 3 <= x <= 4) or (y == 5 and x in (2, 5)):
            return hexrgb("#9c5a42")  # a small smile
        return skin(x, y)

    box(im, 0, 0, 8, 8, 8, front=face, back=hair, top=hair, bottom=skin,
        side=lambda x, y: hair(x, y) if y <= 2 or (y <= 4 and x >= 5) else skin(x, y))

    def torso(x, y):
        if y in (5, 6):
            return hexrgb("#f2c230")
        if y == 0 and 2 <= x <= 5:
            return shade(hexrgb("#2f8f5b"), 0.7)
        return hood(x, y)

    box(im, 16, 16, 8, 12, 4, front=torso, back=hood, side=hood, top=hood, bottom=hood)

    def arm(x, y):
        return skin(x, y) if y >= 10 else (hexrgb("#f2c230") if y in (5, 6) else hood(x, y))

    for u, v in ((40, 16), (32, 48)):
        box(im, u, v, 4, 12, 4, front=arm, back=arm, side=arm, top=hood, bottom=skin)

    def leg(x, y):
        return boot(x, y) if y >= 9 else pants(x, y)

    for u, v in ((0, 16), (16, 48)):
        box(im, u, v, 4, 12, 4, front=leg, back=leg, side=leg, top=pants, bottom=boot)
    return im


def partner_skin():
    """an original companion: long dark-auburn hair, cream knit sweater with a rose band, navy skirt-trousers, boots"""
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    skin, hair = flat("#f0c19a", 40, 0.03), flat("#6b2f1f", 41)
    knit, pants, boot = flat("#efe3cf", 42, 0.05), flat("#2c3757", 43), flat("#3a2418", 44)

    def face(x, y):
        if y <= 1 or (y == 2 and x in (0, 1, 6, 7)) or (y >= 3 and x in (0, 7)):
            return hair(x, y)
        if y == 4 and x in (1, 2, 5, 6):
            return hexrgb("#ffffff") if x in (1, 6) else hexrgb("#3e7d4a")
        if y == 3 and x in (2, 5):
            return hexrgb("#3a1a10")
        if y == 5 and x in (1, 6):
            return hexrgb("#f2a49a")  # blush
        if y == 6 and 3 <= x <= 4:
            return hexrgb("#c0605a")
        return skin(x, y)

    box(im, 0, 0, 8, 8, 8, front=face, back=hair, top=hair, bottom=skin, side=hair)
    box(im, 32, 0, 8, 8, 8, back=lambda x, y: hair(x, y) if y >= 4 else (0, 0, 0, 0))  # hair falls over the back

    def torso(x, y):
        if y <= 3 and (x <= 1 or x >= 6):
            return hair(x, y)  # hair over the shoulders, front
        if y in (6, 7):
            return hexrgb("#d9657a")
        return knit(x, y)

    def torso_b(x, y):
        return hair(x, y) if y <= 6 else (hexrgb("#d9657a") if y in (6, 7) else knit(x, y))

    box(im, 16, 16, 8, 12, 4, front=torso, back=torso_b, side=knit, top=knit, bottom=knit)

    def arm(x, y):
        return skin(x, y) if y >= 10 else (hexrgb("#d9657a") if y in (6, 7) else knit(x, y))

    for u, v in ((40, 16), (32, 48)):
        box(im, u, v, 4, 12, 4, front=arm, back=arm, side=arm, top=knit, bottom=skin)

    def leg(x, y):
        return boot(x, y) if y >= 9 else pants(x, y)

    for u, v in ((0, 16), (16, 48)):
        box(im, u, v, 4, 12, 4, front=leg, back=leg, side=leg, top=pants, bottom=boot)
    return im


def glowstone():
    rng = random.Random(50)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), hexrgb(rng.choices(["#ffd98a", "#f4b94e", "#c98a3a", "#fff1c4"], [4, 4, 2, 1])[0]))
    return im


def _soft(col, seed, j):
    rng = random.Random(seed)
    c = hexrgb(col)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), shade(c, 1 + rng.uniform(-j, j)))
    return im


def wool(col, seed):
    rng = random.Random(seed)
    c = hexrgb(col)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            f = 1 + rng.uniform(-0.06, 0.06) + (0.05 if (x + y * 3) % 5 == 0 else 0) - (0.06 if (x * 2 + y) % 7 == 0 else 0)
            im.putpixel((x, y), shade(c, f))
    return im


def stone():
    return noise(16, ["#8a8790", "#7b7882", "#96939c", "#6e6b75"], 60, [4, 3, 2, 1])


def moon():
    rng = random.Random(61)
    im = Image.new("RGBA", (16, 16))
    craters = [(4, 4, 2), (11, 6, 3), (6, 12, 2), (13, 13, 1)]
    for y in range(16):
        for x in range(16):
            c = shade(hexrgb("#fdf6dc"), rng.uniform(0.96, 1.03))
            for cx, cy, r in craters:
                d = (x - cx) ** 2 + (y - cy) ** 2
                if d <= r * r:
                    c = shade(hexrgb("#e8dcb4"), rng.uniform(0.95, 1.02))
            im.putpixel((x, y), c)
    return im


def villager_skin():
    """an original merchant: grey-haired, plum robe with gold trim, brown under-tunic"""
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    skin, hair = flat("#c98f62", 30, 0.03), flat("#9a9a9a", 31)
    robe, tunic, legs = flat("#6b2d6e", 32), flat("#6a4a2c", 33), flat("#3a2b22", 34)

    def face(x, y):  # 8 x 10
        if y <= 1:
            return hair(x, y)
        if y == 3 and 1 <= x <= 6:
            return hexrgb("#5a5a5a")  # one long brow
        if y == 4 and x in (1, 2, 5, 6):
            return hexrgb("#ffffff") if x in (1, 6) else hexrgb("#3d7a3a")
        if y == 8 and 2 <= x <= 5:
            return hexrgb("#7a4a36")
        return skin(x, y)

    box(im, 0, 0, 8, 10, 8, front=face, back=hair, top=hair, bottom=skin,
        side=lambda x, y: hair(x, y) if y <= 2 or (y <= 6 and x >= 6) else skin(x, y))
    box(im, 24, 0, 2, 4, 2, front=flat("#b97f55", 35), back=skin, side=flat("#b97f55", 36), top=skin, bottom=skin)  # nose
    box(im, 16, 20, 8, 12, 6, front=tunic, back=tunic, side=tunic, top=tunic, bottom=tunic)

    def robe_f(x, y):  # 8 x 20, gold trim down the middle and at the hem
        if y >= 18 or x in (3, 4) and y < 18:
            return hexrgb("#d9a62a") if (x in (3, 4) and y % 3 != 2) or y >= 18 else robe(x, y)
        return robe(x, y)

    def robe_s(x, y):
        return hexrgb("#d9a62a") if y >= 18 else robe(x, y)

    box(im, 0, 38, 8, 20, 6, front=robe_f, back=robe_s, side=robe_s, top=robe, bottom=robe)
    box(im, 44, 22, 4, 8, 4, front=robe, back=robe, side=robe, top=robe, bottom=skin)  # sleeves
    box(im, 40, 38, 8, 4, 4, front=lambda x, y: skin(x, y) if 2 <= x <= 5 else robe(x, y),
        back=robe, side=robe, top=robe, bottom=lambda x, y: skin(x, y) if 2 <= x <= 5 else robe(x, y))  # folded hands
    box(im, 0, 22, 4, 12, 4, front=legs, back=legs, side=legs, top=legs, bottom=flat("#20160f", 37))
    return im


# ------------------------------------------------------------------ models + blockstates
FACES = ("down", "up", "north", "south", "west", "east")
M = {
    "block/cube": {"elements": [{"from": [0, 0, 0], "to": [16, 16, 16],
                                 "faces": {f: {"texture": f"#{f}", "cullface": f} for f in FACES}}]},
    "block/cube_all": {"parent": "block/cube", "textures": {"particle": "#all", **{f: "#all" for f in FACES}}},
    "block/cube_column": {"parent": "block/cube", "textures": {"particle": "#side", "up": "#end", "down": "#end",
                                                               **{f: "#side" for f in FACES[2:]}}},
    "block/cube_bottom_top": {"parent": "block/cube", "textures": {"particle": "#side", "up": "#top", "down": "#bottom",
                                                                   **{f: "#side" for f in FACES[2:]}}},
    "block/cross": {"textures": {"particle": "#cross"}, "elements": [
        {"from": [0.8, 0, 8], "to": [15.2, 16, 8], "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True},
         "faces": {"north": {"uv": [0, 0, 16, 16], "texture": "#cross"}, "south": {"uv": [0, 0, 16, 16], "texture": "#cross"}}},
        {"from": [8, 0, 0.8], "to": [8, 16, 15.2], "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True},
         "faces": {"west": {"uv": [0, 0, 16, 16], "texture": "#cross"}, "east": {"uv": [0, 0, 16, 16], "texture": "#cross"}}}]},
    "block/stairs": {"elements": [
        {"from": [0, 0, 0], "to": [16, 8, 16], "faces": {
            "down": {"texture": "#bottom", "cullface": "down"}, "up": {"texture": "#top"},
            "north": {"texture": "#side", "cullface": "north"}, "south": {"texture": "#side", "cullface": "south"},
            "west": {"texture": "#side", "cullface": "west"}, "east": {"texture": "#side", "cullface": "east"}}},
        {"from": [8, 8, 0], "to": [16, 16, 16], "faces": {
            "up": {"texture": "#top", "cullface": "up"}, "north": {"texture": "#side", "cullface": "north"},
            "south": {"texture": "#side", "cullface": "south"}, "west": {"texture": "#side"},
            "east": {"texture": "#side", "cullface": "east"}}}]},
    "block/torch_wall": {"textures": {"particle": "#torch"}, "elements": [
        {"from": [-1, 3.5, 7], "to": [1, 13.5, 9], "rotation": {"origin": [0, 3.5, 8], "axis": "z", "angle": -22.5},
         "faces": {"west": {"uv": [7, 6, 9, 16], "texture": "#torch"}, "east": {"uv": [7, 6, 9, 16], "texture": "#torch"},
                   "north": {"uv": [7, 6, 9, 16], "texture": "#torch"}, "south": {"uv": [7, 6, 9, 16], "texture": "#torch"},
                   "up": {"uv": [7, 6, 9, 8], "texture": "#torch"}, "down": {"uv": [7, 13, 9, 15], "texture": "#torch"}}}]},
    "block/torch": {"textures": {"particle": "block/torch", "torch": "block/torch"}, "elements": [
        {"from": [7, 0, 7], "to": [9, 10, 9],
         "faces": {"west": {"uv": [7, 6, 9, 16], "texture": "#torch"}, "east": {"uv": [7, 6, 9, 16], "texture": "#torch"},
                   "north": {"uv": [7, 6, 9, 16], "texture": "#torch"}, "south": {"uv": [7, 6, 9, 16], "texture": "#torch"},
                   "up": {"uv": [7, 6, 9, 8], "texture": "#torch"}, "down": {"uv": [7, 13, 9, 15], "texture": "#torch", "cullface": "down"}}}]},
    "block/air": {"textures": {"particle": "block/glass"}},
    "block/grass_block": {"parent": "block/cube_bottom_top", "textures": {"top": "block/grass_block_top", "bottom": "block/dirt", "side": "block/grass_block_side"}},
    "block/dirt_path": {"textures": {"particle": "block/dirt"}, "elements": [{"from": [0, 0, 0], "to": [16, 15, 16], "faces": {
        "down": {"texture": "block/dirt", "cullface": "down"}, "up": {"texture": "block/dirt_path_top"},
        **{f: {"uv": [0, 1, 16, 16], "texture": "block/dirt_path_side", "cullface": f} for f in FACES[2:]}}}]},
    "block/oak_log": {"parent": "block/cube_column", "textures": {"end": "block/oak_log_top", "side": "block/oak_log"}},
    "block/oak_log_horizontal": {"parent": "block/cube_column", "textures": {"end": "block/oak_log_top", "side": "block/oak_log"}},
    "block/spruce_stairs": {"parent": "block/stairs", "textures": {"particle": "block/spruce_planks", "bottom": "block/spruce_planks", "top": "block/spruce_planks", "side": "block/spruce_planks"}},
    "block/wall_torch": {"parent": "block/torch_wall", "textures": {"torch": "block/torch"}},
}
DREAM = ("white_concrete", "brown_concrete", "light_gray_concrete", "black_concrete", "red_wool", "pink_wool", "purple_wool",
         "stone", "sea_lantern")
for b in ("dirt", "cobblestone", "oak_planks", "spruce_planks", "glass", "oak_leaves", "glowstone") + DREAM:
    M[f"block/{b}"] = {"parent": "block/cube_all", "textures": {"all": f"block/{b}"}}
for b in ("short_grass", "poppy", "dandelion"):
    M[f"block/{b}"] = {"parent": "block/cross", "textures": {"cross": f"block/{b}"}}

BS = {b: {"variants": {"": {"model": f"minecraft:block/{b}"}}}
      for b in ("air", "dirt", "cobblestone", "oak_planks", "spruce_planks", "glass", "oak_leaves", "short_grass", "poppy", "dandelion", "dirt_path",
                "glowstone", "torch") + DREAM}
BS["grass_block"] = {"variants": {"snowy=false": {"model": "minecraft:block/grass_block"}, "snowy=true": {"model": "minecraft:block/grass_block"}}}
BS["oak_log"] = {"variants": {"axis=y": {"model": "minecraft:block/oak_log"},
                              "axis=x": {"model": "minecraft:block/oak_log_horizontal", "x": 90, "y": 90},
                              "axis=z": {"model": "minecraft:block/oak_log_horizontal", "x": 90}}}
BS["spruce_stairs"] = {"variants": {f"facing={f},half=bottom,shape=straight": dict({"model": "minecraft:block/spruce_stairs", "uvlock": True}, **({"y": r} if r else {}))
                                    for f, r in (("east", 0), ("south", 90), ("west", 180), ("north", 270))}}
BS["wall_torch"] = {"variants": {f"facing={f}": dict({"model": "minecraft:block/wall_torch"}, **({"y": r} if r else {}))
                                 for f, r in (("east", 0), ("south", 90), ("west", 180), ("north", 270))}}

LANG = {"entity.minecraft.player": "Player", "entity.minecraft.villager": "Villager",
        **{f"block.minecraft.{b}": b.replace("_", " ").title() for b in BS}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "voxel-pack")
    out = ap.parse_args().out
    tex = out / NS / "textures"
    pngs = {
        "block/grass_block_top": grass_top(), "block/grass_block_side": grass_side(), "block/dirt": dirt(),
        "block/dirt_path_top": path_top(), "block/dirt_path_side": path_side(), "block/cobblestone": cobble(),
        "block/oak_planks": planks("#b48a52", 12), "block/spruce_planks": planks("#6f4f2e", 13),
        "block/oak_log": log_side(), "block/oak_log_top": log_top(), "block/oak_leaves": leaves(), "block/glass": glass(),
        "block/short_grass": sprite(short_grass), "block/poppy": sprite(flower("#d8322c", "#2a2a2a", 14)),
        "block/dandelion": sprite(flower("#f4d22a", "#e09a1a", 15)), "block/torch": sprite(torch),
        "block/glowstone": glowstone(),
        "block/white_concrete": _soft("#f4f1ec", 70, 0.02), "block/brown_concrete": _soft("#5b3820", 71, 0.05),
        "block/light_gray_concrete": _soft("#b9bcc4", 72, 0.03), "block/black_concrete": _soft("#22232b", 73, 0.05),
        "block/red_wool": wool("#d8304a", 74), "block/pink_wool": wool("#f59ac0", 75), "block/purple_wool": wool("#9b5de5", 76),
        "block/stone": stone(), "block/sea_lantern": moon(),
        "entity/player/wide/hero": hero_skin(), "entity/player/wide/partner": partner_skin(),"entity/villager/villager": villager_skin(),
    }
    for k, im in pngs.items():
        p = tex / f"{k}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p)
    for k, m in M.items():
        p = out / NS / "models" / f"{k}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(m, indent=1), encoding="utf-8")
    for k, b in BS.items():
        p = out / NS / "blockstates" / f"{k}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(b, indent=1), encoding="utf-8")
    p = out / NS / "lang/en_us.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(LANG, indent=1), encoding="utf-8")
    print(f"wrote {len(pngs)} textures, {len(M)} models, {len(BS)} blockstates -> {out}")


if __name__ == "__main__":
    main()
