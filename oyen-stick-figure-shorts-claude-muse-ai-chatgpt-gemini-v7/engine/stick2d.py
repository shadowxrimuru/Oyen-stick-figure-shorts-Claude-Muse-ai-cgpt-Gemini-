#!/usr/bin/env python3
"""stick2d.py — 2D stick figure renderer for the 'Oyen Stick Figure' v6 skill.

Draws 1080x1920 PNG frames (30fps) from timeline.json:
  python3 stick2d.py timeline.json outdir [--shot N] [--ss 1.5]

v6 (new vs v5, at Ade's request, 5 Dec 2026 ~04:24 WIB):
- BOTTOM TEXT ~12% SMALLER (TEXT_SCALE = 0.88): the Indonesian text,
  dalil pill, and English subtitle all shrink slightly but stay
  clearly readable.
- TOP SCENE BIGGER & CLEARER: figure 520 -> 600 px (+15%, lines
  7 -> 8 px), full moon r 62 -> 74 (+19%, halo + craters grow with it),
  minimalist-maximalist house x1.15, trees 1.0/0.8/0.45 -> 1.08/0.9/0.52
  (left tree shifted x 64 -> 48 so its canopy doesn't hit the house,
  small distant tree shifted x 775 -> 760 so it doesn't merge with
  the large tree's canopy), the sky word "ALLAH" 96 -> 110, sparkle r 26 -> 32,
  heart r 28 -> 34, light beam w 180 -> 210.
- NEW LAYOUT — scene/motion graphic on TOP, bilingual text at the BOTTOM:
  scene zone y 0..~1080 (sky, full moon, house, 3 trees, figure,
  ground line at ground_y=1080); text zone y 1240..1820 (large Indonesian
  text + dalil pill + English subtitle) — the text block is CENTERED automatically
  in the text zone, with no overlap with figure/props. The "y" field in
  the timeline = legacy v1–v4, ignored since v5.
- skyword "ALLAH" moved up to y 270 (the moon moved up to y 170 with it).
v4: three trees. v3: FULL BLUE face + black features, expression posture, full
moon, minimalist-maximalist house.
- FULL BLUE solid face (head filled with the figure's color) + DEEP BLACK
  eyes/mouth/brows (high contrast, clearly readable); open mouth during lip-sync = a full
  black ellipse.
- Body language follows expression (EXPR_POSTURE): each expression shifts
  shoulders/head/arms (sad slumped, happy open, tired bent over, etc.).
- FULL moon (not crescent) + soft halo + faint craters — so it isn't
  too similar to the reference.
- House redesigned: minimalist maximalist — 2 warm glowing windows,
  paneled door + handle, chimney, stone path, small bush.
v2: complete facial expression system (13 expressions), blinking, lip-sync, English
subtitles, sweep highlight, one picture per shot. One idea = one scene (shot).
Each shot: the same night setting (navy sky, full moon, stars, hills,
lit house, trees), one thin-line light-blue / beige stick figure,
optional prayer mat, and motion text (pop). Camera: slow push-in.
Transitions: soft fade through black.

Deterministic: stars are seeded per shot, no Math.random in the output.
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30
# ---- layout v5: scene on TOP, bilingual text at the BOTTOM ----
# Scene zone: y 0..ground line (SCENE_GROUND_Y). Text zone:
# y TEXT_ZONE_TOP..TEXT_ZONE_BOTTOM — text block (main + pill + subtitle)
# auto-centered in this zone by draw_texts. Bottom edge 1820
# leaves ~100 px from the bottom edge (safe from the 1.04x push-in zoom crop).
# v7 (at Ade's request, 5 Dec 2026): CHARACTER STANDS RIGHT ABOVE THE TEXT —
# the ground line is NO LONGER 1080 (middle of the frame); each shot uses its own ground_y
# computed from the top of its text block: ground_y = min_top - 96,
# i.e. the stepping stones (the lowest scene element, gy+76) + a 20 px gap above
# the measured top of the text (draw_texts probe ss=1, prog=1). The result: the feet
# sit ~96 px above the text (standing), the prayer mat (sajadah) ~32 px above the text
# (prostrating/sitting, feet on the prayer mat ~66 px above the text). The dark band
# that used to sit between the old ground line (1080) and the text is now filled with sky +
# hills + house + trees + figure. ground_y per shot lives in timeline.json;
# SCENE_GROUND_Y below is only a fallback when a shot doesn't specify one.
SCENE_GROUND_Y = 1320
TEXT_ZONE_TOP = 1240
TEXT_ZONE_BOTTOM = 1820
# v6 (at Ade's request, 5 Dec 2026): bottom text ~12% smaller, scene
# on top bigger & clearer — the space freed by the smaller text
# is used to enlarge the figure, moon, house, trees, and picture.
TEXT_SCALE = 0.88    # bottom text size multiplier (main + pill + subtitle)
FIG_H_DEFAULT = 600  # default figure height, px (v5: 520)
MOON_R = 74          # full moon radius, px (v5: 62)
HOUSE_SCALE = 1.15   # minimalist-maximalist house size multiplier
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---- palette (see SKILL.md) ----
SKY_TOP = (10, 15, 36)
SKY_BOT = (28, 43, 74)
GROUND = (13, 21, 38)
HILL = (16, 27, 48)
MOON = (245, 233, 200)
STAR = (255, 255, 255)
HOUSE = (42, 33, 24)
WINDOW = (255, 201, 92)
MAT = (122, 74, 58)
MAT_BORDER = (217, 160, 91)
BLUE = (143, 216, 255)
BEIGE = (234, 217, 168)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)
FACE_BLACK = (0, 0, 0)  # v3: eyes + brows + mouth in DEEP BLACK on the blue face
SUB = (184, 196, 216)  # translated subtitle: smaller & dimmer
PILL_BG = (42, 58, 95)

# ---- facial expressions (v2) ----
# eyes: dot | arc (smiling eyes ^ ^) | closed (shut eyes v) |
# wide (wide eyes) | half (half-closed)
# brows: None | up (raised) | inner_up (inner ends raised) |
# one_up (one brow raised) | down (slanting down)
# mouth: flat | smile | big_smile | frown | open_o | tilt | slight_open
# tear: True = a small tear drop under the eye
EXPRESSIONS = {
    "netral":   {"eyes": "dot",    "brows": None,       "mouth": "flat"},
    "senyum":   {"eyes": "dot",    "brows": None,       "mouth": "smile"},
    "bahagia":  {"eyes": "arc",    "brows": "up",       "mouth": "big_smile"},
    "tenang":   {"eyes": "closed", "brows": None,       "mouth": "flat"},
    "khusyuk":  {"eyes": "closed", "brows": None,       "mouth": "flat"},
    "haru":     {"eyes": "closed", "brows": None,       "mouth": "smile", "tear": True},
    "rindu":    {"eyes": "dot",    "brows": "inner_up", "mouth": "flat"},
    "syukur":   {"eyes": "closed", "brows": None,       "mouth": "big_smile"},
    "sedih":    {"eyes": "dot",    "brows": "inner_up", "mouth": "frown"},
    "terkejut": {"eyes": "wide",   "brows": "up",       "mouth": "open_o"},
    "lelah":    {"eyes": "half",   "brows": "down",     "mouth": "slight_open"},
    "semangat": {"eyes": "wide",   "brows": "up",       "mouth": "big_smile"},
    "bertanya": {"eyes": "dot",    "brows": "one_up",   "mouth": "tilt"},
}

COLORS = {"blue": BLUE, "beige": BEIGE, "gold": GOLD, "white": WHITE}

# ---- body language follows expression (v3) ----
# Each expression shifts joints (in units of H): head (dx, dy),
# shoulders (dx, dy), and arm mode. Positive dy = down (slumping),
# negative dy = up (upright/raised). Applied in draw_figure AFTER
# pose interpolation — NOT for the sujud/ruku/lie poses (those pose shapes
# are already fixed: forehead on the prayer mat / flat back / lying down).
# arms: hang (hanging limp) | relax (relaxed at the sides) | raise (raised
# up) | open_small (chest slightly open) | chest (hands to the chest) |
# ask (right hand slightly raised, asking)
EXPR_POSTURE = {
    "netral":   {},
    "senyum":   {"head": (0.0, -0.005), "sho": (0.0, -0.005), "arms": "open_small"},
    "bahagia":  {"head": (0.0, -0.010), "sho": (0.0, -0.010), "arms": "raise"},
    "tenang":   {"head": (0.005, 0.010), "sho": (0.0, 0.008), "arms": "relax"},
    "khusyuk":  {"head": (0.005, 0.015), "sho": (0.0, 0.010), "arms": "relax"},
    "haru":     {"head": (0.005, 0.015), "sho": (0.0, 0.010), "arms": "chest"},
    "rindu":    {"head": (0.005, 0.010), "sho": (0.0, 0.005), "arms": "chest"},
    "syukur":   {"head": (0.005, 0.012), "sho": (0.0, 0.005), "arms": "open_small"},
    "sedih":    {"head": (0.010, 0.020), "sho": (0.0, 0.020), "arms": "hang"},
    "terkejut": {"head": (0.0, -0.008), "sho": (-0.010, -0.008), "arms": "raise"},
    "lelah":    {"head": (0.010, 0.020), "sho": (0.0, 0.025), "arms": "hang"},
    "semangat": {"head": (0.0, -0.010), "sho": (0.0, -0.010), "arms": "raise"},
    "bertanya": {"head": (0.010, -0.005), "sho": (0.0, 0.0), "arms": "ask"},
}
# poses NOT affected by expression posture (their shapes are fixed / already set)
NO_POSTURE_POSES = {"sujud", "ruku", "lie"}

ARM_OFFSETS = {
    # (elb_l, wri_l, elb_r, wri_r) — each (dx, dy) in units of H
    "hang":       ((0.0, 0.030), (0.0, 0.050), (0.0, 0.030), (0.0, 0.050)),
    "relax":      ((0.0, 0.015), (0.0, 0.020), (0.0, 0.015), (0.0, 0.020)),
    "raise":      ((-0.030, -0.050), (-0.050, -0.110),
                   (0.030, -0.050), (0.050, -0.110)),
    "open_small": ((-0.020, -0.010), (-0.040, -0.020),
                   (0.020, -0.010), (0.040, -0.020)),
    "chest":      ((0.020, -0.010), (0.040, -0.040),
                   (-0.020, -0.010), (-0.040, -0.040)),
    "ask":        ((0.0, 0.015), (0.0, 0.020),
                   (0.020, -0.030), (0.030, -0.070)),
}


def apply_expr_posture(J, H, expr_name):
    """Shift joints to follow the expression (v3): the body feels it too.
    J = dict of local joints (returned as a new dict)."""
    spec = EXPR_POSTURE.get(expr_name) or {}
    if not spec:
        return J
    J = dict(J)
    for key in ("head", "sho", "hip"):
        if key in spec and key in J:
            dx, dy = spec[key]
            J[key] = (J[key][0] + dx * H, J[key][1] + dy * H)
    mode = spec.get("arms")
    if mode and mode in ARM_OFFSETS:
        offs = ARM_OFFSETS[mode]
        for key, (dx, dy) in zip(("elb_l", "wri_l", "elb_r", "wri_r"), offs):
            if key in J:
                J[key] = (J[key][0] + dx * H, J[key][1] + dy * H)
    return J


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, max(8, int(size)))


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) * (1 - t)


# ---------------------------------------------------------------- background
def sky_gradient(w, h, ground_y):
    """Vertical navy sky -> horizon, dark ground below ground_y."""
    top = np.array(SKY_TOP, dtype=np.float32)
    bot = np.array(SKY_BOT, dtype=np.float32)
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    grad = top[None, None, :] * (1 - ys) + bot[None, None, :] * ys
    img = np.repeat(np.repeat(grad, w, axis=1), 1, axis=2)
    img = img.astype(np.uint8)
    img[ground_y:, :, :] = GROUND
    return Image.fromarray(img, "RGB").convert("RGBA")


def draw_tree(d, tx, gy, scale, ss, canopy=(14, 24, 18),
              trunk=(18, 26, 20)):
    """One minimalist dark-silhouette tree: straight trunk + 3-ellipse canopy.
    scale = size relative to the large tree (1.0). The default color is
    the same dark silhouette as the v1–v3 trees; a distant tree may be given
    a slightly lighter color so it reads as farther away."""
    tx = int(tx * ss)
    d.line([tx, gy, tx, gy - int(190 * scale * ss)], fill=trunk + (255,),
           width=max(4, int(12 * scale * ss)))
    for cx, cy, cr in [(0, -215, 62), (-48, -175, 46), (48, -178, 48)]:
        d.ellipse([tx + int(cx * scale * ss) - int(cr * scale * ss),
                   gy + int(cy * scale * ss) - int(cr * scale * ss),
                   tx + int(cx * scale * ss) + int(cr * scale * ss),
                   gy + int(cy * scale * ss) + int(cr * scale * ss)],
                  fill=canopy + (255,))


def build_background(shot, ss):
    """Static background per shot (sky, moon, hills, house, trees). Stars are
    drawn per frame (twinkling).
    v3: FULL moon (not crescent) + soft halo + faint craters;
    house redesigned — minimalist maximalist (2 warm windows, paneled
    door, chimney, stone path, bush). Halos/glows are drawn on a transparent
    overlay and then composited (reason: see draw_stars) — drawing directly
    with a small alpha on the frame would become a full color when converted to RGB."""
    w, h = int(W * ss), int(H * ss)
    gy = int(shot.get("ground_y", SCENE_GROUND_Y) * ss)
    bg = sky_gradient(w, h, gy)
    d = ImageDraw.Draw(bg, "RGBA")
    ov = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    moon = shot.get("bg", {}).get("moon", [830, 170])
    mx, my = int(moon[0] * ss), int(moon[1] * ss)
    mr = int(MOON_R * ss)
    # soft full-moon halo (3 layers, wider = dimmer) —
    # v6: the halo grows with the moon (x MOON_R/62)
    for rr, al in ((int(179 * ss), 6), (int(125 * ss), 12), (int(95 * ss), 26)):
        od.ellipse([mx - rr, my - rr, mx + rr, my + rr],
                   fill=(245, 233, 200, al))
    # full moon disc (not a crescent — the v3 distinction from the reference)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=MOON + (255,))
    # faint craters (3 darker cream spots, full alpha but close in color)
    # v6: crater positions + sizes scaled x MOON_R/62 to stay proportional
    crater = (222, 206, 170, 255)
    for cx, cy, cr in [(-21, -14, 12), (17, 10, 15), (-2, 26, 10), (26, -24, 7)]:
        d.ellipse([mx + int(cx * ss) - int(cr * ss), my + int(cy * ss) - int(cr * ss),
                   mx + int(cx * ss) + int(cr * ss), my + int(cy * ss) + int(cr * ss)],
                  fill=crater)
    # hills (two ellipse silhouettes)
    d.ellipse([-int(500 * ss), gy - int(150 * ss), int(700 * ss), gy + int(120 * ss)],
              fill=HILL + (255,))
    d.ellipse([int(500 * ss), gy - int(190 * ss), int(1600 * ss), gy + int(140 * ss)],
              fill=HILL + (255,))
    # ground line
    d.rectangle([0, gy, w, gy + int(4 * ss)], fill=(24, 34, 58, 255))
    bgd = shot.get("bg", {})
    if bgd.get("house", True):
        # ---- house v3: minimalist maximalist ----
        # Neat proportions: body 240x165, overhanging roof, chimney, 2 windows
        # warm and glowing (large + small), paneled door + handle + steps
        # stone path to the front, small bush. Clean lines, just enough detail
        # — not busy, not empty.
        hx, hw, hh = int(140 * ss), int(240 * ss * HOUSE_SCALE), int(165 * ss * HOUSE_SCALE)
        hy = gy - hh
        # body
        d.rectangle([hx, hy, hx + hw, gy], fill=HOUSE + (255,))
        # overhanging triangular roof + lighter edge line (fascia)
        roof = [(hx - int(18 * ss * HOUSE_SCALE), hy), (hx + hw + int(18 * ss * HOUSE_SCALE), hy),
                (hx + hw // 2, hy - int(78 * ss * HOUSE_SCALE))]
        d.polygon(roof, fill=(30, 24, 18, 255))
        d.line([roof[0], roof[2]], fill=(58, 44, 32, 255), width=max(2, int(3 * ss * HOUSE_SCALE)))
        d.line([roof[2], roof[1]], fill=(58, 44, 32, 255), width=max(2, int(3 * ss * HOUSE_SCALE)))
        # chimney on the right roof slope
        chx = hx + int(172 * ss * HOUSE_SCALE)
        d.rectangle([chx, hy - int(96 * ss * HOUSE_SCALE), chx + int(26 * ss * HOUSE_SCALE), hy - int(28 * ss * HOUSE_SCALE)],
                    fill=(38, 30, 24, 255))
        d.rectangle([chx - int(4 * ss * HOUSE_SCALE), hy - int(102 * ss * HOUSE_SCALE),
                     chx + int(30 * ss * HOUSE_SCALE), hy - int(94 * ss * HOUSE_SCALE)], fill=(48, 38, 30, 255))
        # warm windows (large left + small right) + light glow
        for wx, wy, ww, wh in (
                (hx + int(28 * ss * HOUSE_SCALE), hy + int(52 * ss * HOUSE_SCALE), int(58 * ss * HOUSE_SCALE), int(70 * ss * HOUSE_SCALE)),
                (hx + int(168 * ss * HOUSE_SCALE), hy + int(58 * ss * HOUSE_SCALE), int(46 * ss * HOUSE_SCALE), int(54 * ss * HOUSE_SCALE))):
            # glow: warm yellow halo around the windows (overlay)
            od.rounded_rectangle(
                [wx - int(16 * ss * HOUSE_SCALE), wy - int(16 * ss * HOUSE_SCALE),
                 wx + ww + int(16 * ss * HOUSE_SCALE), wy + wh + int(16 * ss * HOUSE_SCALE)],
                radius=int(10 * ss * HOUSE_SCALE), fill=(255, 201, 92, 22))
            od.rounded_rectangle(
                [wx - int(7 * ss * HOUSE_SCALE), wy - int(7 * ss * HOUSE_SCALE),
                 wx + ww + int(7 * ss * HOUSE_SCALE), wy + wh + int(7 * ss * HOUSE_SCALE)],
                radius=int(8 * ss * HOUSE_SCALE), fill=(255, 201, 92, 30))
            d.rectangle([wx, wy, wx + ww, wy + wh], fill=WINDOW + (255,))
            d.rectangle([wx, wy, wx + ww, wy + wh], outline=(30, 24, 18, 255),
                        width=max(2, int(3 * ss * HOUSE_SCALE)))
            d.line([wx + ww // 2, wy, wx + ww // 2, wy + wh],
                   fill=(30, 24, 18, 255), width=max(2, int(3 * ss * HOUSE_SCALE)))
            d.line([wx, wy + wh // 2, wx + ww, wy + wh // 2],
                   fill=(30, 24, 18, 255), width=max(2, int(3 * ss * HOUSE_SCALE)))
        # paneled door in the middle + gold handle + steps
        dx = hx + int(104 * ss * HOUSE_SCALE)
        dw, dh = int(52 * ss * HOUSE_SCALE), int(84 * ss * HOUSE_SCALE)
        d.rectangle([dx, hy + hh - dh, dx + dw, gy], fill=(24, 19, 14, 255))
        d.rectangle([dx, hy + hh - dh, dx + dw, gy], outline=(52, 40, 28, 255),
                    width=max(2, int(3 * ss * HOUSE_SCALE)))
        d.line([dx + dw // 2, hy + hh - dh, dx + dw // 2, gy],
               fill=(52, 40, 28, 255), width=max(2, int(2 * ss * HOUSE_SCALE)))
        d.line([dx, hy + hh - dh + dh // 2, dx + dw, hy + hh - dh + dh // 2],
               fill=(52, 40, 28, 255), width=max(2, int(2 * ss * HOUSE_SCALE)))
        d.ellipse([dx + dw - int(12 * ss * HOUSE_SCALE), hy + hh - dh // 2 - int(4 * ss * HOUSE_SCALE),
                   dx + dw - int(4 * ss * HOUSE_SCALE), hy + hh - dh // 2 + int(4 * ss * HOUSE_SCALE)],
                  fill=(255, 201, 92, 255))
        d.rectangle([dx - int(8 * ss * HOUSE_SCALE), gy - int(6 * ss * HOUSE_SCALE), dx + dw + int(8 * ss * HOUSE_SCALE), gy],
                    fill=(48, 40, 32, 255))
        # stone path from the door to the front (3 oval stones)
        for sx, sy in ((0, 20), (-8, 44), (6, 68)):
            d.ellipse([hx + int(130 * ss * HOUSE_SCALE) + int(sx * ss) - int(17 * ss * HOUSE_SCALE),
                       gy + int(sy * ss) - int(7 * ss * HOUSE_SCALE),
                       hx + int(130 * ss * HOUSE_SCALE) + int(sx * ss) + int(17 * ss * HOUSE_SCALE),
                       gy + int(sy * ss) + int(7 * ss * HOUSE_SCALE)],
                      fill=(52, 58, 78, 255))
        # small bush to the right of the house
        for cx, cy, cr in ((hw - 6, -14, 15), (hw - 24, -8, 11), (hw + 8, -8, 10)):
            d.ellipse([hx + int(cx * ss) - int(cr * ss), gy + int(cy * ss) - int(cr * ss),
                       hx + int(cx * ss) + int(cr * ss), gy + int(cy * ss) + int(cr * ss)],
                      fill=(14, 26, 18, 255))
    if bgd.get("tree", True):
        # ---- trees v4: THREE minimalist dark-silhouette trees ----
        # 1) large tree on the right (inherited from v1–v3, unchanged);
        # 2) medium tree on the LEFT (new in v4, scale 0.8) — fills the left side
        # of the empty frame, clear of the house (x 140) and the figure (min x 300);
        # 3) small DISTANT tree (new in v4, scale 0.45, slightly lighter color
        # so it reads as distant) at x 775 — fills the gap between the prayer mat
        # (right edge 732) and the large tree (canopy starts at 826), without
        # hitting the figure (max x 620 + prostrating head ~675), the text, or the moon.
        # v6: trees bigger & clearer (1.0/0.8/0.45 -> 1.08/0.9/0.52);
        # left tree shifted x 64 -> 48 so its canopy doesn't hit the house
        # which also grew; small distant tree shifted x 775 -> 760 so
        # its canopy doesn't merge with the large tree's canopy.
        draw_tree(d, 920, gy, 1.08, ss)
        draw_tree(d, 48, gy, 0.9, ss)
        draw_tree(d, 760, gy, 0.52, ss, canopy=(20, 32, 24),
                  trunk=(22, 32, 26))
    bg.alpha_composite(ov)
    return bg


def draw_stars(img, shot, t, ss):
    """Slowly twinkling stars (seeded per shot, deterministic).
    Drawn on an overlay and then composited — PIL ImageDraw does NOT blend
    alpha (pixels are replaced raw), so drawing directly on the frame would make
    all stars fully white and the twinkle would be lost."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rng = random.Random(1000 + shot.get("index", 0))
    n = shot.get("bg", {}).get("stars", 42)
    d = ImageDraw.Draw(ov)
    w, h = img.size
    gy = int(shot.get("ground_y", SCENE_GROUND_Y) * ss)
    for i in range(n):
        x = rng.uniform(20, w - 20)
        y = rng.uniform(20, gy * 0.62)
        r = rng.uniform(1.0, 2.6) * ss
        ph = rng.uniform(0, 6.28)
        a = int(255 * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.25 * t + ph))))
        d.ellipse([x - r, y - r, x + r, y + r], fill=STAR + (a,))
    img.alpha_composite(ov)
    return img

# ---------------------------------------------------------------- figure
def _seg(d, p1, p2, width, color):
    """One line segment + a round joint at its end."""
    d.line([p1, p2], fill=color, width=int(width))
    r = width / 2
    for p in (p1, p2):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def joints_for_pose(pose, H, phase, t):
    """Return a dict of joints in the figure's local coordinates.
    Origin (0,0) = the foothold on the ground; negative y = upward.
    H = figure height (px, already including ss)."""
    J = {}
    if pose == "stand":
        bob = math.sin(2 * math.pi * t / 3.0) * 0.006 * H
        hip = (0.0, -0.48 * H + bob)
        sho = (0.0, -0.80 * H + bob)
        J = {"hip": hip, "sho": sho, "head": (0.0, -0.93 * H + bob),
             "neck": (0.0, -0.84 * H + bob),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H + bob), "wri_l": (-0.12 * H, -0.42 * H + bob),
             "elb_r": (0.10 * H, -0.60 * H + bob), "wri_r": (0.12 * H, -0.42 * H + bob)}
    elif pose == "walk":
        # profile facing right; phase 0..1 = one full step
        p = phase % 1.0
        sw = math.sin(2 * math.pi * p)
        sw2 = math.sin(2 * math.pi * p + math.pi)
        bob = abs(math.cos(2 * math.pi * p)) * 0.012 * H
        hip = (0.0, -0.48 * H + bob)
        sho = (0.02 * H, -0.80 * H + bob)
        head = (0.03 * H, -0.93 * H + bob)
        def leg(a, bend):
            th, sh = 0.24 * H, 0.24 * H
            knee = (hip[0] + math.sin(a) * th, hip[1] + math.cos(a) * th)
            ank = (knee[0] + math.sin(a - bend) * sh, knee[1] + math.cos(a - bend) * sh)
            return knee, ank
        kl, al = leg(0.42 * sw, 0.45 * max(0.0, math.cos(2 * math.pi * p)))
        kr, ar = leg(0.42 * sw2, 0.45 * max(0.0, math.cos(2 * math.pi * p + math.pi)))
        def arm(a):
            el = (sho[0] + math.sin(a) * 0.20 * H, sho[1] + math.cos(a) * 0.20 * H)
            wr = (el[0] + math.sin(a * 0.8) * 0.18 * H, el[1] + math.cos(a * 0.8) * 0.18 * H)
            return el, wr
        el, wl = arm(0.30 * sw2)
        er, wr = arm(0.30 * sw)
        J = {"hip": hip, "sho": sho, "head": head, "neck": (0.015 * H, -0.84 * H + bob),
             "knee_l": kl, "ank_l": al, "knee_r": kr, "ank_r": ar,
             "elb_l": el, "wri_l": wl, "elb_r": er, "wri_r": wr}
    elif pose == "kneel":
        # profile facing right, kneeling on the prayer mat
        J = {"hip": (-0.02 * H, -0.30 * H), "sho": (0.03 * H, -0.62 * H),
             "head": (0.04 * H, -0.75 * H), "neck": (0.035 * H, -0.66 * H),
             "knee_l": (0.10 * H, -0.02 * H), "ank_l": (-0.14 * H, 0.0),
             "knee_r": (0.06 * H, -0.02 * H), "ank_r": (-0.16 * H, 0.0),
             "elb_l": (0.08 * H, -0.46 * H), "wri_l": (0.10 * H, -0.32 * H),
             "elb_r": (0.06 * H, -0.46 * H), "wri_r": (0.09 * H, -0.32 * H)}
    elif pose == "sujud":
        # profile facing right, forehead on the ground. LOW back (not
        # a steep triangle): hips only slightly above the shoulders; head
        # rests on the prayer mat; hands on the prayer mat IN FRONT of the head.
        J = {"hip": (-0.12 * H, -0.20 * H), "sho": (0.05 * H, -0.12 * H),
             "head": (0.17 * H, -0.065 * H), "neck": (0.11 * H, -0.095 * H),
             "knee_l": (-0.03 * H, -0.02 * H), "ank_l": (-0.18 * H, 0.0),
             "knee_r": (-0.06 * H, 0.0), "ank_r": (-0.20 * H, 0.0),
             "elb_l": (0.14 * H, -0.08 * H), "wri_l": (0.28 * H, -0.01 * H),
             "elb_r": (0.12 * H, -0.08 * H), "wri_r": (0.26 * H, -0.01 * H)}
    elif pose == "sit":
        # profile facing right, sitting on the ground, legs straight forward
        J = {"hip": (0.0, -0.12 * H), "sho": (0.01 * H, -0.44 * H),
             "head": (0.02 * H, -0.57 * H), "neck": (0.015 * H, -0.48 * H),
             "knee_l": (0.18 * H, -0.10 * H), "ank_l": (0.30 * H, 0.0),
             "knee_r": (0.16 * H, -0.10 * H), "ank_r": (0.28 * H, 0.0),
             "elb_l": (0.10 * H, -0.30 * H), "wri_l": (0.17 * H, -0.14 * H),
             "elb_r": (0.08 * H, -0.30 * H), "wri_r": (0.15 * H, -0.14 * H)}
    elif pose == "run":
        # profile facing right, running; phase 0..1 = one full step
        p = phase % 1.0
        sw = math.sin(2 * math.pi * p)
        sw2 = math.sin(2 * math.pi * p + math.pi)
        hip = (0.01 * H, -0.47 * H)
        sho = (0.07 * H, -0.79 * H)
        head = (0.10 * H, -0.92 * H)
        def leg(a, bend):
            th, sh = 0.24 * H, 0.24 * H
            knee = (hip[0] + math.sin(a) * th, hip[1] + math.cos(a) * th)
            ank = (knee[0] + math.sin(a - bend) * sh, knee[1] + math.cos(a - bend) * sh)
            return knee, ank
        kl, al = leg(0.60 * sw, 0.80 * max(0.0, math.cos(2 * math.pi * p)))
        kr, ar = leg(0.60 * sw2, 0.80 * max(0.0, math.cos(2 * math.pi * p + math.pi)))
        def arm(a):
            el = (sho[0] + math.sin(a) * 0.18 * H, sho[1] + math.cos(a) * 0.18 * H)
            wr = (el[0] + math.sin(a * 0.7 + 0.5) * 0.16 * H,
                  el[1] + math.cos(a * 0.7 + 0.5) * 0.16 * H)
            return el, wr
        el, wl = arm(0.45 * sw2)
        er, wr = arm(0.45 * sw)
        J = {"hip": hip, "sho": sho, "head": head, "neck": (0.085 * H, -0.83 * H),
             "knee_l": kl, "ank_l": al, "knee_r": kr, "ank_r": ar,
             "elb_l": el, "wri_l": wl, "elb_r": er, "wri_r": wr}
    elif pose == "jump":
        # front; jumping — the ONLY pose with feet off the ground.
        # Must be followed by a landing pose (stand) in the same shot.
        J = {"hip": (0.0, -0.38 * H), "sho": (0.0, -0.70 * H),
             "head": (0.0, -0.83 * H), "neck": (0.0, -0.74 * H),
             "knee_l": (-0.06 * H, -0.20 * H), "ank_l": (-0.08 * H, -0.06 * H),
             "knee_r": (0.06 * H, -0.20 * H), "ank_r": (0.08 * H, -0.06 * H),
             "elb_l": (-0.14 * H, -0.82 * H), "wri_l": (-0.18 * H, -0.98 * H),
             "elb_r": (0.14 * H, -0.82 * H), "wri_r": (0.18 * H, -0.98 * H)}
    elif pose == "bow":
        # profile facing right, bowing (body ~50 degrees)
        J = {"hip": (0.0, -0.46 * H), "sho": (0.16 * H, -0.62 * H),
             "head": (0.22 * H, -0.68 * H), "neck": (0.19 * H, -0.65 * H),
             "knee_l": (-0.02 * H, -0.24 * H), "ank_l": (-0.03 * H, 0.0),
             "knee_r": (0.02 * H, -0.24 * H), "ank_r": (0.03 * H, 0.0),
             "elb_l": (0.20 * H, -0.48 * H), "wri_l": (0.24 * H, -0.30 * H),
             "elb_r": (0.18 * H, -0.48 * H), "wri_r": (0.22 * H, -0.30 * H)}
    elif pose == "lie":
        # profile facing right, lying down/sleeping on the ground
        J = {"hip": (0.0, -0.06 * H), "sho": (0.30 * H, -0.06 * H),
             "head": (0.44 * H, -0.06 * H), "neck": (0.37 * H, -0.06 * H),
             "knee_l": (-0.14 * H, -0.04 * H), "ank_l": (-0.28 * H, -0.02 * H),
             "knee_r": (-0.12 * H, -0.08 * H), "ank_r": (-0.26 * H, -0.06 * H),
             "elb_l": (0.22 * H, -0.12 * H), "wri_l": (0.10 * H, -0.10 * H),
             "elb_r": (0.24 * H, -0.02 * H), "wri_r": (0.12 * H, 0.0)}
    elif pose == "sit_chair":
        # profile facing right, sitting on a chair (chair drawn by the engine)
        J = {"hip": (-0.02 * H, -0.26 * H), "sho": (0.0, -0.58 * H),
             "head": (0.01 * H, -0.71 * H), "neck": (0.005 * H, -0.62 * H),
             "knee_l": (0.16 * H, -0.26 * H), "ank_l": (0.16 * H, 0.0),
             "knee_r": (0.14 * H, -0.26 * H), "ank_r": (0.14 * H, 0.0),
             "elb_l": (0.06 * H, -0.42 * H), "wri_l": (0.12 * H, -0.30 * H),
             "elb_r": (0.04 * H, -0.42 * H), "wri_r": (0.10 * H, -0.30 * H)}
    elif pose == "squat":
        # profile facing right, squatting
        J = {"hip": (-0.02 * H, -0.16 * H), "sho": (0.04 * H, -0.48 * H),
             "head": (0.05 * H, -0.61 * H), "neck": (0.045 * H, -0.52 * H),
             "knee_l": (0.12 * H, -0.14 * H), "ank_l": (0.10 * H, 0.0),
             "knee_r": (0.10 * H, -0.14 * H), "ank_r": (0.08 * H, 0.0),
             "elb_l": (0.10 * H, -0.34 * H), "wri_l": (0.16 * H, -0.20 * H),
             "elb_r": (0.08 * H, -0.34 * H), "wri_r": (0.14 * H, -0.20 * H)}
    # ---- prayer movements (profile facing right, on the prayer mat) ----
    elif pose == "takbir":
        # standing, both hands raised to the ears
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.72 * H), "wri_l": (-0.06 * H, -0.88 * H),
             "elb_r": (0.10 * H, -0.72 * H), "wri_r": (0.06 * H, -0.88 * H)}
    elif pose == "qiyam":
        # standing, arms folded (right hand over left on the chest)
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.06 * H, -0.62 * H), "wri_l": (0.06 * H, -0.70 * H),
             "elb_r": (0.06 * H, -0.60 * H), "wri_r": (-0.04 * H, -0.68 * H)}
    elif pose == "ruku":
        # flat back, hands on the knees
        J = {"hip": (-0.06 * H, -0.44 * H), "sho": (0.14 * H, -0.44 * H),
             "head": (0.24 * H, -0.46 * H), "neck": (0.19 * H, -0.45 * H),
             "knee_l": (-0.04 * H, -0.22 * H), "ank_l": (-0.04 * H, 0.0),
             "knee_r": (0.0, -0.22 * H), "ank_r": (0.0, 0.0),
             "elb_l": (0.10 * H, -0.36 * H), "wri_l": (0.02 * H, -0.24 * H),
             "elb_r": (0.12 * H, -0.38 * H), "wri_r": (0.04 * H, -0.24 * H)}
    elif pose == "itidal":
        # standing upright, rising from ruku, arms relaxed slightly away
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.12 * H, -0.60 * H), "wri_l": (-0.15 * H, -0.40 * H),
             "elb_r": (0.12 * H, -0.60 * H), "wri_r": (0.15 * H, -0.40 * H)}
    elif pose == "duduk_iftirasy":
        # sitting between the two sujud: sitting on the left foot, right foot upright
        J = {"hip": (-0.02 * H, -0.14 * H), "sho": (0.02 * H, -0.46 * H),
             "head": (0.03 * H, -0.59 * H), "neck": (0.025 * H, -0.50 * H),
             "knee_l": (0.10 * H, -0.02 * H), "ank_l": (-0.14 * H, 0.0),
             "knee_r": (0.12 * H, -0.02 * H), "ank_r": (0.16 * H, -0.10 * H),
             "elb_l": (0.08 * H, -0.32 * H), "wri_l": (0.12 * H, -0.18 * H),
             "elb_r": (0.06 * H, -0.32 * H), "wri_r": (0.10 * H, -0.18 * H)}
    elif pose == "tasyahud":
        # like duduk_iftirasy, right hand raised (index finger pointing)
        J = {"hip": (-0.02 * H, -0.14 * H), "sho": (0.02 * H, -0.46 * H),
             "head": (0.03 * H, -0.59 * H), "neck": (0.025 * H, -0.50 * H),
             "knee_l": (0.10 * H, -0.02 * H), "ank_l": (-0.14 * H, 0.0),
             "knee_r": (0.12 * H, -0.02 * H), "ank_r": (0.16 * H, -0.10 * H),
             "elb_l": (0.08 * H, -0.32 * H), "wri_l": (0.12 * H, -0.18 * H),
             "elb_r": (0.08 * H, -0.34 * H), "wri_r": (0.14 * H, -0.52 * H)}
    elif pose == "salam":
        # sitting, head turned to the right (head shifted +0.05H; face="side")
        J = {"hip": (0.0, -0.12 * H), "sho": (0.01 * H, -0.44 * H),
             "head": (0.06 * H, -0.57 * H), "neck": (0.03 * H, -0.48 * H),
             "knee_l": (0.18 * H, -0.10 * H), "ank_l": (0.30 * H, 0.0),
             "knee_r": (0.16 * H, -0.10 * H), "ank_r": (0.28 * H, 0.0),
             "elb_l": (0.10 * H, -0.30 * H), "wri_l": (0.17 * H, -0.14 * H),
             "elb_r": (0.08 * H, -0.30 * H), "wri_r": (0.15 * H, -0.14 * H)}
    # ---- everyday movements (profile facing right) ----
    elif pose == "eat":
        # sitting, right hand bringing food to the mouth
        J = {"hip": (0.0, -0.12 * H), "sho": (0.01 * H, -0.44 * H),
             "head": (0.02 * H, -0.57 * H), "neck": (0.015 * H, -0.48 * H),
             "knee_l": (0.18 * H, -0.10 * H), "ank_l": (0.30 * H, 0.0),
             "knee_r": (0.16 * H, -0.10 * H), "ank_r": (0.28 * H, 0.0),
             "elb_l": (0.10 * H, -0.30 * H), "wri_l": (0.16 * H, -0.16 * H),
             "elb_r": (0.10 * H, -0.32 * H), "wri_r": (0.06 * H, -0.50 * H)}
    elif pose == "drink":
        # standing, right hand raising a glass to the mouth
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H), "wri_l": (-0.12 * H, -0.42 * H),
             "elb_r": (0.10 * H, -0.62 * H), "wri_r": (0.06 * H, -0.82 * H)}
    elif pose == "read":
        # sitting, both hands holding a book in front of the chest
        J = {"hip": (0.0, -0.12 * H), "sho": (0.01 * H, -0.44 * H),
             "head": (0.02 * H, -0.57 * H), "neck": (0.015 * H, -0.48 * H),
             "knee_l": (0.18 * H, -0.10 * H), "ank_l": (0.30 * H, 0.0),
             "knee_r": (0.16 * H, -0.10 * H), "ank_r": (0.28 * H, 0.0),
             "elb_l": (0.08 * H, -0.32 * H), "wri_l": (0.14 * H, -0.38 * H),
             "elb_r": (0.06 * H, -0.32 * H), "wri_r": (0.12 * H, -0.38 * H)}
    elif pose == "write":
        # sitting, right hand writing low in front
        J = {"hip": (0.0, -0.12 * H), "sho": (0.01 * H, -0.44 * H),
             "head": (0.02 * H, -0.57 * H), "neck": (0.015 * H, -0.48 * H),
             "knee_l": (0.18 * H, -0.10 * H), "ank_l": (0.30 * H, 0.0),
             "knee_r": (0.16 * H, -0.10 * H), "ank_r": (0.28 * H, 0.0),
             "elb_l": (0.10 * H, -0.30 * H), "wri_l": (0.16 * H, -0.16 * H),
             "elb_r": (0.10 * H, -0.30 * H), "wri_r": (0.20 * H, -0.14 * H)}
    elif pose == "sweep":
        # standing, body slightly leaning, both hands holding a broom
        # (broom drawn by the engine as a prop)
        J = {"hip": (0.0, -0.47 * H), "sho": (0.05 * H, -0.78 * H),
             "head": (0.07 * H, -0.91 * H), "neck": (0.06 * H, -0.82 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (0.08 * H, -0.60 * H), "wri_l": (0.18 * H, -0.38 * H),
             "elb_r": (0.06 * H, -0.62 * H), "wri_r": (0.16 * H, -0.40 * H)}
    elif pose == "cook":
        # standing, one arm stirring forward-down
        J = {"hip": (0.0, -0.48 * H), "sho": (0.02 * H, -0.80 * H),
             "head": (0.02 * H, -0.93 * H), "neck": (0.01 * H, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H), "wri_l": (-0.12 * H, -0.42 * H),
             "elb_r": (0.12 * H, -0.60 * H), "wri_r": (0.22 * H, -0.44 * H)}
    elif pose == "lift":
        # knees bent, back straight, both hands holding a box below
        # (box drawn by the engine as a prop)
        J = {"hip": (-0.04 * H, -0.34 * H), "sho": (0.04 * H, -0.64 * H),
             "head": (0.06 * H, -0.77 * H), "neck": (0.05 * H, -0.68 * H),
             "knee_l": (0.08 * H, -0.18 * H), "ank_l": (0.06 * H, 0.0),
             "knee_r": (0.04 * H, -0.18 * H), "ank_r": (0.02 * H, 0.0),
             "elb_l": (0.06 * H, -0.46 * H), "wri_l": (0.12 * H, -0.28 * H),
             "elb_r": (0.04 * H, -0.46 * H), "wri_r": (0.10 * H, -0.28 * H)}
    # ---- social/emotional movements ----
    elif pose == "wave":
        # front; right hand waving (wrist-swing phase)
        sway = math.sin(2 * math.pi * phase) * 0.04 * H
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H), "wri_l": (-0.12 * H, -0.42 * H),
             "elb_r": (0.13 * H, -0.74 * H), "wri_r": (0.17 * H + sway, -0.96 * H)}
    elif pose == "point":
        # profile; right arm straight, pointing forward
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.01 * H, -0.93 * H), "neck": (0.005 * H, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H), "wri_l": (-0.12 * H, -0.42 * H),
             "elb_r": (0.12 * H, -0.72 * H), "wri_r": (0.26 * H, -0.72 * H)}
    elif pose == "pray":
        # front; both hands raised open in front of the chest (praying)
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.08 * H, -0.62 * H), "wri_l": (-0.10 * H, -0.80 * H),
             "elb_r": (0.08 * H, -0.62 * H), "wri_r": (0.10 * H, -0.80 * H)}
    elif pose == "cry":
        # front; both hands covering the face (crying)
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.12 * H, -0.66 * H), "wri_l": (-0.05 * H, -0.88 * H),
             "elb_r": (0.12 * H, -0.66 * H), "wri_r": (0.05 * H, -0.88 * H)}
    elif pose == "laugh":
        # front; head slightly raised, one hand on the belly (laughing)
        J = {"hip": (0.0, -0.48 * H), "sho": (-0.01 * H, -0.80 * H),
             "head": (0.0, -0.95 * H), "neck": (-0.005 * H, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H), "wri_l": (-0.12 * H, -0.42 * H),
             "elb_r": (0.10 * H, -0.58 * H), "wri_r": (0.04 * H, -0.52 * H)}
    elif pose == "dance":
        # front; arms in a V up, one knee lifting alternately (phase)
        if math.sin(2 * math.pi * phase) > 0:
            kl, al = (-0.08 * H, -0.30 * H), (-0.12 * H, -0.16 * H)
            kr, ar = (0.035 * H, -0.24 * H), (0.035 * H, 0.0)
        else:
            kl, al = (-0.035 * H, -0.24 * H), (-0.035 * H, 0.0)
            kr, ar = (0.08 * H, -0.30 * H), (0.12 * H, -0.16 * H)
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": kl, "ank_l": al, "knee_r": kr, "ank_r": ar,
             "elb_l": (-0.14 * H, -0.86 * H), "wri_l": (-0.20 * H, -1.00 * H),
             "elb_r": (0.14 * H, -0.86 * H), "wri_r": (0.20 * H, -1.00 * H)}
    elif pose == "shake":
        # profile; right arm forward-down for a handshake
        # (one figure; the partner = a second figure in a future version)
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.01 * H, -0.93 * H), "neck": (0.005 * H, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.10 * H, -0.60 * H), "wri_l": (-0.12 * H, -0.42 * H),
             "elb_r": (0.10 * H, -0.64 * H), "wri_r": (0.24 * H, -0.52 * H)}
    elif pose == "hug":
        # front; both arms open forward (hugging)
        # (one figure; the partner = a second figure in a future version)
        J = {"hip": (0.0, -0.48 * H), "sho": (0.0, -0.80 * H),
             "head": (0.0, -0.93 * H), "neck": (0.0, -0.84 * H),
             "knee_l": (-0.035 * H, -0.24 * H), "ank_l": (-0.035 * H, 0.0),
             "knee_r": (0.035 * H, -0.24 * H), "ank_r": (0.035 * H, 0.0),
             "elb_l": (-0.14 * H, -0.70 * H), "wri_l": (-0.24 * H, -0.62 * H),
             "elb_r": (0.14 * H, -0.70 * H), "wri_r": (0.24 * H, -0.62 * H)}
    else:
        raise ValueError("pose tak dikenal: %s" % pose)
    return J


def blend_joints(Ja, Jb, t):
    return {k: (lerp(Ja[k][0], Jb[k][0], t), lerp(Ja[k][1], Jb[k][1], t))
            for k in Ja}


def draw_figure(img, pose_keys, t, x, ground_y, H, color, glow, ss, face="front",
                expr_keys=None, speech=None):
    """Draw the figure. pose_keys: list [(t_abs, pose, phase)] — the active pose
    is interpolated from the previous key over TRANS (0.7 s).
    expr_keys (v2): list [(t_abs, expression_name)] — the face follows the
    latest key whose time has passed. speech (v2): list of [t0, t1] speech
    windows in shot time — the mouth opens and closes while speaking, closed
    (the expression's mouth) during pauses. Blinking: about every 3.2 seconds, for 0.12 seconds."""
    TRANS = 0.7
    cur = pose_keys[0]
    prev = None
    for k in pose_keys:
        if k[0] <= t:
            if cur[0] < k[0]:
                prev = cur
            cur = k
    J = joints_for_pose(cur[1], H, cur[2] if len(cur) > 2 else 0.0, t)
    if prev is not None and t - cur[0] < TRANS and prev[1] != cur[1]:
        Jp = joints_for_pose(prev[1], H, prev[2] if len(prev) > 2 else 0.0, t)
        J = blend_joints(Jp, J, smooth((t - cur[0]) / TRANS))
    # active expression (used for face + body posture)
    expr = "netral"
    for ek in (expr_keys or []):
        if ek[0] <= t:
            expr = ek[1]
    # v3: body follows expression — except poses whose shapes are fixed
    if cur[1] not in NO_POSTURE_POSES:
        J = apply_expr_posture(J, H, expr)
    ox, oy = x, ground_y
    P = {k: (ox + v[0], oy + v[1]) for k, v in J.items()}
    lw = max(3, int(8 * ss))  # v6: figure lines slightly thicker (7 -> 8)
    head_r = 0.09 * H
    # chair prop (sit_chair pose): drawn BEHIND the figure
    if cur[1] == "sit_chair":
        dc = ImageDraw.Draw(img, "RGBA")
        chair = (60, 70, 95, 255)
        cw = max(3, int(5 * ss))
        _seg(dc, (ox - 0.12 * H, oy - 0.26 * H), (ox + 0.16 * H, oy - 0.26 * H), cw, chair)
        _seg(dc, (ox - 0.12 * H, oy - 0.26 * H), (ox - 0.12 * H, oy - 0.62 * H), cw, chair)
        _seg(dc, (ox - 0.10 * H, oy - 0.26 * H), (ox - 0.10 * H, oy), cw, chair)
        _seg(dc, (ox + 0.14 * H, oy - 0.26 * H), (ox + 0.14 * H, oy), cw, chair)
    # glow: 2 wide layers + low alpha
    if glow:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for wdt, al in ((lw * 3, 26), (lw * 2, 48)):
            for a, b in (("sho", "hip"), ("hip", "knee_l"), ("knee_l", "ank_l"),
                         ("hip", "knee_r"), ("knee_r", "ank_r"), ("sho", "elb_l"),
                         ("elb_l", "wri_l"), ("sho", "elb_r"), ("elb_r", "wri_r"),
                         ("sho", "neck")):
                _seg(od, P[a], P[b], wdt, color + (al,))
            od.ellipse([P["head"][0] - head_r * 1.25, P["head"][1] - head_r * 1.25,
                        P["head"][0] + head_r * 1.25, P["head"][1] + head_r * 1.25],
                       outline=color + (al,), width=int(wdt))
        img.alpha_composite(ov)
    d = ImageDraw.Draw(img, "RGBA")
    col = color + (255,)
    for a, b in (("sho", "hip"), ("hip", "knee_l"), ("knee_l", "ank_l"),
                 ("hip", "knee_r"), ("knee_r", "ank_r"), ("sho", "elb_l"),
                 ("elb_l", "wri_l"), ("sho", "elb_r"), ("elb_r", "wri_r"),
                 ("sho", "neck")):
        _seg(d, P[a], P[b], lw, col)
    # head: a circle FILLED with the figure's color (v3: FULL BLUE solid face) —
    # opaque fill so arm segments passing behind the head don't
    # cut through the circle.
    d.ellipse([P["head"][0] - head_r, P["head"][1] - head_r,
               P["head"][0] + head_r, P["head"][1] + head_r],
              fill=color + (255,), outline=col, width=lw)
    # face (v2): expression + blinking + lip-sync. Sujud = no face.
    if cur[1] != "sujud":
        speaking = any(a <= t <= b for a, b in (speech or []))
        mouth_open = 0.0
        if speaking:
            mouth_open = 0.25 + 0.75 * abs(math.sin(2 * math.pi * 4.2 * t))
        blink = any(abs(t - (1.0 + 3.2 * k)) < 0.06 for k in range(0, 20))
        draw_face(d, P, H, ss, color, expr, mouth_open, blink, face)
    # hand props: broom (sweep) & box (lift) — drawn in front of the hands
    if cur[1] == "sweep":
        dp = ImageDraw.Draw(img, "RGBA")
        wood = (150, 120, 80, 255)
        pw = max(2, int(4 * ss))
        _seg(dp, (ox + 0.17 * H, oy - 0.39 * H), (ox + 0.36 * H, oy), pw, wood)
        _seg(dp, (ox + 0.36 * H, oy), (ox + 0.30 * H, oy + 0.02 * H), pw, wood)
        _seg(dp, (ox + 0.36 * H, oy), (ox + 0.42 * H, oy + 0.02 * H), pw, wood)
    elif cur[1] == "lift":
        dp = ImageDraw.Draw(img, "RGBA")
        box = (200, 170, 120, 255)
        dp.rectangle([ox + 0.07 * H, oy - 0.265 * H, ox + 0.19 * H, oy - 0.175 * H],
                     outline=box, width=max(2, int(4 * ss)))
    return img


def draw_mat(img, x, ground_y, w, ss):
    """Prayer mat (sajadah) on the ground: flat trapezoid + border + top curve."""
    d = ImageDraw.Draw(img, "RGBA")
    top = ground_y - int(6 * ss)
    bot = ground_y + int(64 * ss)
    hw = w / 2
    d.polygon([(x - hw, top), (x + hw, top), (x + hw + 22 * ss, bot),
               (x - hw - 22 * ss, bot)], fill=MAT + (255,))
    d.polygon([(x - hw, top), (x + hw, top), (x + hw + 22 * ss, bot),
               (x - hw - 22 * ss, bot)], outline=MAT_BORDER + (255,),
              width=max(2, int(4 * ss)))
    d.polygon([(x - hw + 16 * ss, top + 12 * ss), (x + hw - 16 * ss, top + 12 * ss),
               (x + hw - 2 * ss, bot - 12 * ss), (x - hw + 2 * ss, bot - 12 * ss)],
              outline=MAT_BORDER + (160,), width=max(2, int(2 * ss)))
    d.arc([x - int(46 * ss), top - int(6 * ss), x + int(46 * ss), top + int(52 * ss)],
          start=180, end=360, fill=MAT_BORDER + (220,), width=max(2, int(3 * ss)))
    return img

# ---------------------------------------------------------------- face (v2)
def draw_face(d, P, H, ss, color, expr_name, mouth_open, blink, face="front"):
    """Stick figure face: eyes + brows + mouth according to the expression.
    mouth_open 0..1 = open mouth (lip-sync while speaking); 0 = the expression's mouth.
    blink = eyes currently blinking (a flat line). Sujud doesn't call this.
    v3: FULL BLUE solid face, so ALL facial features (eyes, brows, mouth,
    tears) are drawn in DEEP BLACK — if they stayed blue, the features would sink into
    the face. An open mouth while speaking = a FULL BLACK ellipse (not a line)."""
    spec = EXPRESSIONS.get(expr_name, EXPRESSIONS["netral"])
    col = FACE_BLACK + (255,)
    lw = max(2, int(4 * ss))
    hx, hy = P["head"]
    eye_y = hy - 0.01 * H
    mouth_y = hy + 0.048 * H
    if face == "front":
        eye_dxs = [-0.032 * H, 0.032 * H]
        mouth_x = hx
    else:
        eye_dxs = [0.045 * H]
        mouth_x = hx + 0.030 * H
    # --- brows ---
    brow_y = hy - 0.050 * H
    brow_len = 0.028 * H
    for i, dx in enumerate(eye_dxs):
        bx = hx + dx
        kind = spec.get("brows")
        lift = 0.0
        tilt = 0.0
        if kind == "up":
            lift = -0.008 * H
        elif kind == "inner_up":
            tilt = -0.006 * H  # inner end (toward the middle of the face) raised
        elif kind == "one_up" and i == 0:
            lift = -0.010 * H
        elif kind == "down":
            tilt = 0.005 * H
        # the INNER end = the side facing the middle of the face (v3: fixed a v2 bug —
        # the inner end used to be swapped with the outer end, so the
        # inner_up (rindu/sedih) brows formed a V like anger instead).
        if face == "front":
            inner = bx + brow_len / 2 if dx < 0 else bx - brow_len / 2
        else:
            inner = bx - brow_len / 2
        # draw a brow as a short line; tilt raises the inner end
        x1, x2 = bx - brow_len / 2, bx + brow_len / 2
        y1 = brow_y + lift + (tilt if x1 == inner else 0)
        y2 = brow_y + lift + (tilt if x2 == inner else 0)
        d.line([(x1, y1), (x2, y2)], fill=col, width=lw)
    # --- eyes ---
    for dx in eye_dxs:
        ex = hx + dx
        kind = spec["eyes"]
        if blink and kind in ("dot", "wide", "half"):
            d.line([(ex - 0.015 * H, eye_y), (ex + 0.015 * H, eye_y)],
                   fill=col, width=lw)
            continue
        if kind == "dot":
            er = max(2, int(3.5 * ss))
            d.ellipse([ex - er, eye_y - er, ex + er, eye_y + er], fill=col)
        elif kind == "wide":
            er = max(3, int(6 * ss))
            d.ellipse([ex - er, eye_y - er, ex + er, eye_y + er], fill=col)
        elif kind == "arc":  # smiling eyes ^ ^
            d.arc([ex - 0.016 * H, eye_y - 0.012 * H, ex + 0.016 * H, eye_y + 0.012 * H],
                  start=180, end=360, fill=col, width=lw)
        elif kind == "closed":  # shut eyes v
            d.arc([ex - 0.016 * H, eye_y - 0.012 * H, ex + 0.016 * H, eye_y + 0.012 * H],
                  start=0, end=180, fill=col, width=lw)
        elif kind == "half":
            d.line([(ex - 0.014 * H, eye_y), (ex + 0.014 * H, eye_y)],
                   fill=col, width=lw)
            er = max(2, int(2.5 * ss))
            d.ellipse([ex - er, eye_y + 0.006 * H - er, ex + er, eye_y + 0.006 * H + er],
                      fill=col)
    # --- tears (haru) ---
    if spec.get("tear"):
        tx = hx + eye_dxs[-1]
        ty = eye_y + 0.032 * H
        tr = max(2, int(3.2 * ss))
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=col)
        d.polygon([(tx - tr * 0.7, ty - tr * 0.6), (tx + tr * 0.7, ty - tr * 0.6),
                   (tx, ty - tr * 2.2)], fill=col)
    # --- mouth ---
    if mouth_open > 0.2:
        # open mouth (speaking): a FULL BLACK ellipse, its height following
        # mouth_open — clearly readable on the blue face, even while blinking.
        mw, mh = 0.034 * H, (0.006 + 0.022 * mouth_open) * H
        d.ellipse([mouth_x - mw / 2, mouth_y - mh / 2,
                   mouth_x + mw / 2, mouth_y + mh / 2],
                  fill=col)
        return
    kind = spec["mouth"]
    if kind == "flat":
        d.line([(mouth_x - 0.025 * H, mouth_y), (mouth_x + 0.025 * H, mouth_y)],
               fill=col, width=lw)
    elif kind == "slight_open":
        d.line([(mouth_x - 0.020 * H, mouth_y), (mouth_x + 0.020 * H, mouth_y)],
               fill=col, width=lw)
    elif kind == "smile":
        d.arc([mouth_x - 0.028 * H, mouth_y - 0.014 * H,
               mouth_x + 0.028 * H, mouth_y + 0.014 * H],
              start=0, end=180, fill=col, width=lw)
    elif kind == "big_smile":
        d.arc([mouth_x - 0.034 * H, mouth_y - 0.020 * H,
               mouth_x + 0.034 * H, mouth_y + 0.020 * H],
              start=0, end=180, fill=col, width=lw)
    elif kind == "frown":
        d.arc([mouth_x - 0.028 * H, mouth_y - 0.014 * H,
               mouth_x + 0.028 * H, mouth_y + 0.014 * H],
              start=180, end=360, fill=col, width=lw)
    elif kind == "open_o":
        r = 0.012 * H
        d.ellipse([mouth_x - r, mouth_y - r, mouth_x + r, mouth_y + r],
                  fill=col)
    elif kind == "tilt":
        d.line([(mouth_x - 0.022 * H, mouth_y + 0.005 * H),
                (mouth_x + 0.022 * H, mouth_y - 0.005 * H)],
               fill=col, width=lw)


def draw_picture(img, pic, t, ss, fig_x=None, ground_y=None):
    """Picture elements per shot (v2): sparkle | path | beam | skyword | heart.
    Timeline coordinates (1080x1920 space); fig_x = the figure's x position (timeline).
    Everything is drawn on an overlay and then composited (reason: see draw_stars) —
    without an overlay, a small-alpha fill would become a full color when the frame is converted
    to RGB (the v2 round-1 beam flaw: a dense gold column)."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    kind = pic.get("type")
    if kind == "sparkle":
        cx, cy = pic["x"] * ss, pic["y"] * ss
        r = pic.get("r", 26) * ss * (1 + 0.15 * math.sin(2 * math.pi * 0.8 * t))
        a = int(150 + 80 * math.sin(2 * math.pi * 0.8 * t))
        pts = []
        for i in range(8):
            ang = math.pi / 2 + i * math.pi / 4
            rr = r if i % 2 == 0 else r * 0.25
            pts.append((cx + rr * math.cos(ang), cy - rr * math.sin(ang)))
        d.polygon(pts, fill=GOLD + (max(0, a),))
    elif kind == "path":
        # dotted trail on the ground behind the walking figure
        if fig_x is None:
            return img
        y = (ground_y if ground_y is not None else SCENE_GROUND_Y * ss) - 2 * ss
        x0 = pic.get("x0", 300) * ss
        step = 36 * ss
        xx = x0
        while xx < fig_x * ss - 20 * ss:
            d.ellipse([xx - 4 * ss, y - 4 * ss, xx + 4 * ss, y + 4 * ss],
                      fill=BLUE + (110,))
            xx += step
    elif kind == "beam":
        # soft light beam from the sky to the prayer mat
        x = pic["x"] * ss
        w = pic.get("w", 180) * ss
        gy = ground_y if ground_y is not None else SCENE_GROUND_Y * ss
        d.polygon([(x - w, 200 * ss), (x + w, 200 * ss),
                   (x + w * 0.45, gy), (x - w * 0.45, gy)], fill=GOLD + (22,))
        d.line([(x - w, 200 * ss), (x - w * 0.45, gy)], fill=GOLD + (60,),
               width=max(2, int(3 * ss)))
        d.line([(x + w, 200 * ss), (x + w * 0.45, gy)], fill=GOLD + (60,),
               width=max(2, int(3 * ss)))
    elif kind == "skyword":
        # big word in the sky (reference pattern B): "A L L A H"
        if t < pic.get("t0", 0.5):
            return img
        prog = ease_out((t - pic.get("t0", 0.5)) / 1.5)
        txt = " ".join(list(pic.get("text", "ALLAH")))
        size = pic.get("size", 120) * ss
        fnt = font(size)
        tw = d.textlength(txt, font=fnt)
        x = (img.size[0] - tw) / 2
        y = pic.get("y", 270) * ss
        d.text((x, y), txt, font=fnt, fill=GOLD + (int(210 * prog),))
    elif kind == "heart":
        # outline heart — parametric, gently pulsing
        cx, cy = pic["x"] * ss, pic["y"] * ss
        sc = pic.get("r", 30) * ss / 16.0 * (1 + 0.06 * math.sin(2 * math.pi * 0.7 * t))
        pts = []
        for deg in range(0, 361, 6):
            a = math.radians(deg)
            px = 16 * math.sin(a) ** 3
            py = (13 * math.cos(a) - 5 * math.cos(2 * a)
                  - 2 * math.cos(3 * a) - math.cos(4 * a))
            pts.append((cx + px * sc, cy - py * sc))
        d.line(pts, fill=GOLD + (220,), width=max(3, int(5 * ss)), joint="curve")
    img.alpha_composite(ov)
    return img

# ---------------------------------------------------------------- text
def draw_texts(img, texts, t, ss):
    """Motion text v2: pop (scale 0.9->1 + 0.25 s fade). One gold accent word
    + a SWEEP HIGHLIGHT behind the accent word (widening 0.35 s after
    the pop). English translated subtitle (sub_lines) below the text/pill: small
    font (40 px), dim color, auto-fit <= 880 px (v6). Hierarchy: large main text
    -> dalil pill -> small subtitle.
    v5 (Ade's new layout): the bilingual text block is CENTERED in the bottom text zone
    (TEXT_ZONE_TOP..TEXT_ZONE_BOTTOM, y 1240..1820) — compute the WHOLE
    block's height first, then center it; the "y" field in the timeline (legacy v1–v4) is ignored.
    The scene zone (sky, moon, house, trees, figure) is on TOP and never
    covered by text.
    v6 (at Ade's request, 5 Dec 2026): ALL text sizes are multiplied by TEXT_SCALE
    (0.88) — main text, dalil pill, and English subtitle ~12% smaller,
    still clearly readable; the shrunken block is re-centered automatically."""
    if not texts:
        return img
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    Wpx, Hpx = img.size
    for tx in texts:
        if not (tx["t0"] <= t <= tx["t1"]):
            continue
        prog = ease_out((t - tx["t0"]) / 0.25)
        # auto-fit: shrink the font until the widest line fits (max 880 px,
        # v6: 1000 x TEXT_SCALE — so the LONGEST line shrinks too
        # by 12%, not just held at the old cap)
        base_size = tx.get("size", 72) * ss * TEXT_SCALE
        probe = font(base_size)
        widest = max(d.textlength(line, font=probe) for line in tx["lines"])
        if widest > 880 * ss:
            base_size *= (880 * ss) / widest
        size = base_size * (0.9 + 0.1 * prog)
        fnt = font(size)
        alpha = int(255 * prog)
        lines = tx["lines"]
        accent = tx.get("accent")
        lh = size * 1.25
        main_h = lh * len(lines)
        # v5: the WHOLE block's height (main + pill + subtitle) first, then
        # center the block in the bottom text zone.
        pill = tx.get("pill")
        pill_h = (26 + 58) * ss * TEXT_SCALE if pill else 0
        subs = tx.get("sub_lines") or ([tx["sub"]] if tx.get("sub") else [])
        ssize, sf, slh = 0, None, 0
        if subs:
            ssize = 40 * ss * TEXT_SCALE
            sf = font(ssize, bold=False)
            widest_sub = max(d.textlength(s, font=sf) for s in subs)
            if widest_sub > 880 * ss:
                ssize *= (880 * ss) / widest_sub
                sf = font(ssize, bold=False)
            slh = ssize * 1.35
        sub_h = (22 * ss + slh * len(subs)) if subs else 0
        block_h = main_h + pill_h + sub_h
        y0 = ((TEXT_ZONE_TOP + TEXT_ZONE_BOTTOM) / 2) * ss - block_h / 2
        total_h = main_h
        # compute each word's position first (for the accent highlight)
        laid = []
        for li, line in enumerate(lines):
            words = line.split(" ")
            widths = [d.textlength(w + " ", font=fnt) for w in words]
            tw = sum(widths) - d.textlength(" ", font=fnt)
            x = (Wpx - tw) / 2
            y = y0 + li * lh
            for w, wd in zip(words, widths):
                laid.append((w, x, y, wd))
                x += wd
        # sweep highlight behind the accent word (v2)
        if accent:
            prog2 = ease_out((t - tx["t0"] - 0.15) / 0.35)
            for w, x, y, wd in laid:
                if w.strip("!?.,") == accent:
                    hw = wd * prog2
                    # v6: coordinates rounded to int — Pillow 10.2
                    # rounded_rectangle can raise ValueError (y1<y0) on
                    # certain float combinations (narrow pills); int is safe.
                    d.rounded_rectangle(
                        [int(x - 12 * ss), int(y + size * 0.10),
                         int(x - 12 * ss + hw + 24 * ss),
                         int(y + size * 0.78)],
                        radius=int(14 * ss), fill=GOLD + (int(85 * prog2),))
        for w, x, y, wd in laid:
            col = GOLD if (accent and w.strip("!?.,") == accent) else \
                COLORS.get(tx.get("color", "white"), WHITE)
            d.text((x, y), w, font=fnt, fill=col + (alpha,))
        # small dalil pill (v6: follows TEXT_SCALE)
        below = y0 + total_h
        if pill:
            pf = font(34 * ss * TEXT_SCALE)
            pw = d.textlength(pill, font=pf) + 44 * ss * TEXT_SCALE
            ph = 58 * ss * TEXT_SCALE
            px = (Wpx - pw) / 2
            py = y0 + total_h + 26 * ss * TEXT_SCALE
            # v6: coordinates rounded to int (reason: see the highlight
            # above — Pillow 10.2 rounded_rectangle + float = ValueError
            # on certain combinations; this crash was found in the v6 smoke test
            # on the "HR. MUSLIM" pill and fixed here)
            d.rounded_rectangle([int(px), int(py), int(px + pw), int(py + ph)],
                                radius=int(ph // 2),
                                fill=PILL_BG + (int(230 * prog),))
            tw = d.textlength(pill, font=pf)
            d.text((px + (pw - tw) / 2, py + (ph - 34 * ss * TEXT_SCALE) / 2 - 4 * ss),
                   pill, font=pf, fill=WHITE + (alpha,))
            below = py + ph
        # English translated subtitle (v2; the font size was already computed
        # above for block centering — reused here)
        if subs:
            sprog = ease_out((t - tx["t0"] - 0.10) / 0.25)
            sy = below + 22 * ss
            for s in subs:
                tw = d.textlength(s, font=sf)
                d.text(((Wpx - tw) / 2, sy), s, font=sf,
                       fill=SUB + (int(255 * sprog),))
                sy += slh
    img.alpha_composite(ov)
    return img


# ---------------------------------------------------------------- render
def render_shot(shot, shot_start, outdir, ss, only_frames=None):
    n = int(round(shot["dur"] * FPS))
    gy = int(shot.get("ground_y", SCENE_GROUND_Y) * ss)
    bg = build_background(shot, ss)
    zoom = shot.get("zoom", [1.0, 1.0])
    fig = shot.get("figure")
    Hfig = int(shot.get("fig_h", FIG_H_DEFAULT) * ss)
    mat = shot.get("mat")
    for i in range(n):
        if only_frames is not None and i not in only_frames:
            continue
        t = i / FPS
        frame = bg.copy()
        frame = draw_stars(frame, shot, t, ss)
        for pic in shot.get("pictures", []):
            if pic.get("type") != "path":
                frame = draw_picture(frame, pic, t, ss, ground_y=gy)
        if mat:
            frame = draw_mat(frame, mat["x"] * ss, gy, mat["w"] * ss, ss)
        if fig:
            # x position: interpolate the x keys
            keys = fig["keys"]
            x = keys[0].get("x", 540)
            for k in keys:
                if k["t"] <= t:
                    x = k.get("x", x)
            # smooth interpolation between x keys
            for a, b in zip(keys, keys[1:]):
                if a["t"] <= t <= b["t"] and b["t"] > a["t"]:
                    x = lerp(a.get("x", x), b.get("x", x), smooth((t - a["t"]) / (b["t"] - a["t"])))
            for pic in shot.get("pictures", []):
                if pic.get("type") == "path":
                    frame = draw_picture(frame, pic, t, ss, fig_x=x, ground_y=gy)
            pose_keys = [(k["t"], k["pose"], k.get("phase0", 0.0) +
                          (t - k["t"]) * k.get("phase_speed", 0.0)) for k in keys]
            ground = gy + (int(mat["h"] * ss) if mat and fig.get("on_mat") else 0)
            expr_keys = [(e["t"], e["expr"]) for e in fig.get("expr", [])]
            speech = [tuple(w) for w in fig.get("speech", [])]
            draw_figure(frame, pose_keys, t, x * ss, ground, Hfig,
                        COLORS.get(fig.get("color", "blue"), BLUE),
                        fig.get("glow", False), ss, fig.get("face", "front"),
                        expr_keys, speech)
        frame = draw_texts(frame, shot.get("texts", []), t, ss)
        # push-in camera: center crop, then resize to the final size
        z = lerp(zoom[0], zoom[1], t / max(shot["dur"], 0.01))
        w, h = frame.size
        cw, ch = int(w / z), int(h / z)
        cx, cy = (w - cw) // 2, (h - ch) // 2
        frame = frame.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.LANCZOS)
        # soft fade at the start/end of a shot
        fi = i / 6.0
        fo = (n - 1 - i) / 6.0
        a = min(1.0, fi, fo)
        if a < 1.0:
            black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            frame = Image.blend(frame.convert("RGBA"), black, 1 - a).convert("RGB")
        else:
            frame = frame.convert("RGB")
        frame.save(os.path.join(outdir, "f%05d.png" % (shot_start + i)))
    return n


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("outdir")
    ap.add_argument("--shot", type=int, default=-1)
    ap.add_argument("--ss", type=float, default=1.5)
    ap.add_argument("--frames", default="")
    args = ap.parse_args()
    tl = json.load(open(args.timeline))
    os.makedirs(args.outdir, exist_ok=True)
    only = set(int(x) for x in args.frames.split(",") if x) or None
    total = 0
    for si, shot in enumerate(tl["shots"]):
        shot["index"] = si
        if args.shot >= 0 and si != args.shot:
            total += int(round(shot["dur"] * FPS))
            continue
        print("shot %d: dur=%.2f pose=%s" % (si, shot["dur"],
              [k["pose"] for k in shot.get("figure", {}).get("keys", [])]), flush=True)
        total += render_shot(shot, total, args.outdir, args.ss, only)
    print("TOTAL FRAMES: %d (%.2fs)" % (total, total / FPS))


if __name__ == "__main__":
    main()
