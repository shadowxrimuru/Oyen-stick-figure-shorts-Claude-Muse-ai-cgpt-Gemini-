# SKILL — Oyen Stick Figure Shorts — Claude, Muse AI, ChatGPT & Gemini v7

A standalone skill for making vertical 9:16 videos in the **stick figure** style of the Instagram account **@genzotwsurga** ("Gen-Z Otw Surga").
The full reference is in `STUDY.md` in the full version of this skill (profile, 4 reels analyzed, honest limits of the study).

**STANDS ALONE.** This skill is NOT merged with the Oyen skill (v3.15) and NOT with the Claude skill (v2.2.15). Its character is NOT a round 3D head — it is a 2D thin-line stick figure. Do not mix the engine, assets, or rules of either of those into this one.

**NEW IN v7 (at Ade's request, 5 Dec 2026 — after watching demo v6, "Udah bagus cumansi karakter tolong dekat teks jadi diatas teks, bukan ditengah tempat karakternya"):** **THE CHARACTER STANDS RIGHT ABOVE THE TEXT.** The ground line is NO LONGER in the middle of the frame (y=1080, v5–v6) — each shot uses its own `ground_y`, computed from the top of its text block: `ground_y = min_top − 96`, i.e. the lowest scene element (the stepping stones in front of the house, gy+76) + a 20 px gap above the measured top of the text (measured with the engine's own `draw_texts` probe, ss=1, when the text is fully shown). The result: the figure's feet sit ≈ 96 px above the text when standing/walking, the prayer mat (sajadah) ≈ 32 px above the text when prostrating/sitting (feet on the prayer mat ≈ 66 px above the text). The empty dark band between the old ground line and the text is now filled with sky + hills + house + trees + figure. The house, trees, and prayer mat still sit on the same ground line (the ground line may drop, but it stays consistent within a shot) — NOTHING may float, and there must be NO overlap between character ↔ text in any shot. Text size (TEXT_SCALE 0.88) and figure/moon/house/tree sizes stay as in v6. Apart from the ground-line position, EVERYTHING stays as in v6.

**NEW IN v6 (at Ade's request, 5 Dec 2026 — after watching demo v5):** (1) **BOTTOM TEXT ~12% SMALLER** — the Indonesian text, dalil pill, and English subtitle are all multiplied by `TEXT_SCALE = 0.88` in the engine, still clearly readable; (2) **TOP SCENE BIGGER & CLEARER** — the space freed by the smaller text is used to enlarge the scene: figure 520 → 600 px (lines 7 → 8 px), full moon r 62 → 74 (halo + craters grow with it), minimalist-maximalist house ×1.15 (body 276×190), trees 1.0/0.8/0.45 → 1.08/0.9/0.52, the sky word "ALLAH" 96 → 110 px, sparkle r 32, heart r 34, light beam w 210. Apart from that, EVERYTHING stays as in v5.

**NEW IN v5 (at Ade's request, 4 Dec 2026 — demo v3 rated 98%):** **NEW LAYOUT — scene/motion graphic on TOP, bilingual text at the BOTTOM.** The scene zone (sky, full moon, house, three trees, figure, ground line) occupies the top of the frame (ground line at y=1080); the text zone (large Indonesian text + dalil pill + English subtitle) occupies the bottom of the frame (y 1240–1820) and is CENTERED automatically by the engine — with no overlap between text and figure/props. Apart from the layout, EVERYTHING stays as in v4 (three trees, full moon, minimalist-maximalist house, full blue face + black features, body follows expression).

**NEW IN v4 (at Ade's request, 4 Dec 2026 — demo v3 rated 98%):** **THREE trees** in the landscape (previously one) — a big tree on the right (inherited from v1–v3), a medium tree on the left, and a small distant tree in the middle-right; all the same minimalist dark silhouettes, filling the frame without hitting the figure, house, moon, or text. Apart from the trees, EVERYTHING stays as in v3 (full blue face + black features, full moon, minimalist-maximalist house, body follows expression).

**NEW IN v3 (at Ade's request, 4 Dec 2026 — demo v2 "udah bagus", v3 is a visual refinement):** (1) **FULL BLUE solid face** + **deep BLACK eyes/brows/mouth** (high contrast, clearly readable); open mouth during lip-sync = a full black ellipse; (2) **body follows expression** — each expression comes with a body posture (sad = slumped, happy = chest open, tired = bent over, etc. — see §2.1); (3) **FULL moon** (not crescent) + soft halo + faint craters — deliberately different from the reference; (4) **house redesigned — minimalist maximalist:** 2 warm glowing windows, a paneled door + handle, a chimney, a stone path, a small bush.

## 1. CHARACTER — STICK FIGURE

### Basic form
- **Thin lines, not a filled body.** The head = a circle FILLED with the figure's color (v3: **FULL BLUE solid face** — not an empty outline, not a dark fill). Body, arms, legs = straight lines with joints. No filled shoulders/chest/hips, no hair, no clothes.
- **A living face (v3):** eyes + brows + mouth in **deep BLACK** on the blue face — high contrast so it stays readable at small sizes. Open mouth while speaking = a full black ellipse (not a line). See §2 and §3. Before (v2), the facial features were blue on a dark-filled head; now (v3), black features on a blue face.
- **Figure colors:** main **light blue** `#8FD8FF` (sometimes with a soft glow); second figure **beige/cream** `#EAD9A8`. Two colors = two people/times (e.g. child vs adult, past vs present). Do not use other colors for figures. The second figure's face = a solid beige fill, features still black.
- **Glow:** the main figure may glow softly (3 line layers: width 21 low alpha → 13 → 7 full). Glow = a sacred/calm moment, not a default effect.

### Proportions (in units of figure height H; H ≈ 600 px on a 1080×1920 canvas, scale 1 — v6, previously 520)
| Part | Size |
|---|---|
| Head (circle radius) | 0.09 H |
| Neck | 0.04 H |
| Body (shoulders → hips) | 0.32 H |
| Thigh | 0.24 H |
| Calf | 0.24 H |
| Upper arm | 0.20 H |
| Forearm | 0.18 H |
| Line width (stroke) | 8 px (at 1080 wide; v6, previously 7) |
| Foot spacing when standing | ±0.03 H from the axis |

### Neatness (Ade's rule, MANDATORY)
- Clean, straight lines, no wild scribbles, no lines dangling without a joint.
- The figure ALWAYS stands on something: feet on the ground/prayer mat; when prostrating, forehead + knees + palms touch the prayer mat. **Nothing floats** — no figure, prayer mat, or prop floats in the air. The ONE AND ONLY exception: the `jump` pose (jumping) — it must be followed by a landing pose (`stand`) in the same shot.
- When explaining something, **show the real thing** (prayer mat, door, timeline) — not just text.

## 2. EXPRESSION CATALOG (v2, + BODY LANGUAGE v3)

One expression = a distinct combination of **eyes + brows + mouth** that stays READABLE at small sizes (head ≈ 94 px in the finished frame) **+ a matching body posture** (v3 — the body feels it too, not just the face changing). Used through the `expr` key in the timeline: `{"t": 0.0, "expr": "bertanya"}`. Change expression at narration segment boundaries (when the feeling changes), not mid-sentence.

| Expression | Eyes | Brows | Mouth | Body posture (v3) | Used when |
|---|---|---|---|---|---|
| `netral` | black dot | — | flat black line | standing normally | ordinary moments, waiting, listening |
| `senyum` | black dot | — | small black smile | relaxed, chest slightly open | friendly, greetings, closing |
| `bahagia` | smiling arcs (^ ^) black | raised | wide black smile | chest open, arms raised up | good news, laughing |
| `tenang` | shut (v) black | — | flat black line | shoulders relaxed and slightly lowered, head slightly bowed | walking calmly, reflecting |
| `khusyuk` | shut (v) black | — | flat black line | head slightly bowed, shoulders relaxed, arms at the sides | prayer, sujud, supplication |
| `haru` | shut (v) black | — | smile + small black tear drop | head bowed, hand toward the chest | touched, almost crying with joy |
| `rindu` | black dot | inner ends raised | small flat black line | head slightly bowed, hand toward the chest | longing for something/someone |
| `syukur` | shut (v) black | — | wide black smile | head slightly bowed, chest slightly open | grateful, relieved after sujud |
| `sedih` | black dot | inner ends raised | black frown | **shoulders slumped, head bowed, arms hanging** | sad, loss, regret |
| `terkejut` | wide (large) black | raised | small full black "O" | body slightly pulled back, arms raised | shocked, amazed, "so that's it!" |
| `lelah` | half-closed black | slanting down | slightly open flat black | **shoulders dropped, body bent over, arms hanging** | tired, sleepy, exhausted coming home |
| `semangat` | wide (large) black | raised | wide black smile | upright, chest open, arms raised up | let's go!, invitations, running |
| `bertanya` | black dot | ONE brow raised | slanted black | head slightly tilted, right hand slightly raised | asking, "when was the last time...?" |

### 2.1 Body language follows expression (v3)

Rule: **expression is never only in the face.** The engine applies `EXPR_POSTURE` (`engine/stick2d.py`): each expression shifts the shoulders/head/arms in units of figure height H — sad/tired = shoulders down + head bowed + arms hanging; happy/energetic/surprised = arms raised + chest open; khusyuk/tenang/haru/rindu/syukur = head slightly bowed + arms relaxed/toward the chest; bertanya = head tilted + right hand slightly raised.

- Posture is applied AFTER pose interpolation — so it still works when the pose changes (e.g. sitting → praying while grateful).
- **Exception:** posture is NOT applied to the `sujud`, `ruku`, and `lie` poses — their shapes are already fixed (forehead on the prayer mat / flat back / lying down) and must not be changed by expression.
- Expression + movement pairings: `sedih` + `cry`, `bahagia` + `laugh`, `tenang`/`khusyuk` + prayer poses, `bertanya` + question hooks, `syukur` + `sit`/`pray` at the close.
- Do not use `terkejut`/`semangat` for calm/sacred moments — expression must follow the narration, not decorate it.

Note:
- `tenang` and `khusyuk` have the same face shape (shut eyes, flat mouth) — the difference is context: `tenang` is for atmosphere, `khusyuk` is specifically for worship. Their postures are also similar (relaxed bow) — tell them apart through the pose (`walk` vs a prayer pose).

## 3. EYES, MOUTH & LIP-SYNC (v2, full blue face v3)

- **Full blue face, black features (v3):** the head is filled with the figure's color (`#8FD8FF` / `#EAD9A8`); eyes, brows, mouth, and tear drops are drawn in **deep BLACK** — maximum contrast, readable on a small phone. If the features kept the figure's color, they would sink into the blue face.
- **Blinking eyes:** about every 3.2 seconds, the eyes close for 0.12 seconds (a flat black line). Automatic by the engine; does not apply to shut-eye/arc-eye expressions (already closed).
- **Mouth follows the narration (simple lip-sync):** inside a speech window (`speech` in the timeline — a list of [t0, t1] per shot, filled from the audio segment durations), the mouth opens and closes following the rhythm of speech (≈ 4.2 times/second); outside a speech window (pauses/silence), the mouth = the expression's mouth (closed). **A silent character = a fully closed mouth** — no open mouth when not speaking. An open mouth = a **full black ellipse** (v3), its height following the rhythm — still clearly readable even when the head is small.
- **Sujud = no face:** in the `sujud` pose, the head rests on the prayer mat — eyes/mouth are not drawn (visually correct as it is).
- **Front face vs profile:** front = two eyes; profile (facing right) = one eye + mouth shifted toward the facing direction. Choose `face` per shot according to the pose (front-facing poses: `stand` facing the camera, `wave`, `pray`, `cry`, `laugh`, `dance`, `hug`, `jump`; the rest are profile).
- Mouth/eye size follows the head (0.09 H): dot eyes r ≈ 3.5 px, wide smile mouth ≈ 0.034 H — big enough to read on a phone, small enough to stay minimalist.

## 4. VISUAL SYSTEM — ALWAYS NIGHT

This video is **always night**. There are no daytime scenes.

### Palette
| Element | Color |
|---|---|
| Sky top | `#0A0F24` (very dark navy) |
| Sky bottom / horizon | `#1C2B4A` |
| Ground / hills | `#0D1526` and `#101B30` |
| Full moon | `#F5E9C8` (pale cream) + soft halo + faint craters — **v3: full moon, not crescent** (deliberately different from the reference) |
| Stars | `#FFFFFF` (small dots, gently twinkling) |
| House (walls) | `#2A2118` — v3: 2 warm windows, paneled door, chimney, stone path |
| Trees (silhouettes) | `#0E1812` canopy + `#121A14` trunk (large + medium); distant tree `#142018` — **v4: three trees** (large right, medium left, small distant middle-right) |
| House windows | `#FFC95C` (warm yellow — the only warmth in the landscape) + soft glow |
| Prayer mat | `#7A4A3A` + border `#D9A05B` |
| Main text | `#FFFFFF` |
| Key text / accent | `#FFD166` (gold) |
| Dalil text (small pill) | white on `#2A3A5F` |
| English subtitle | `#B8C4D8` (muted blue-grey) |
| Chair prop | `#3C465F` (dark grey) |
| Broom prop | `#967850` (wood) |
| Box prop | `#C8AA78` (cardboard) |

### Fixed landscape ("the stage")
Dark hill silhouettes, **three trees**, one small house with lit windows, flat ground. The SAME elements in every scene — like a fixed stage. **A SMALL figure in a VAST landscape** (figure ≈ 1/4 of the frame height) — the feeling of being small before the night/the trial.

### Trees — three minimalist dark silhouettes (v4)
Three trees, all dark silhouettes (straight trunk + 3-ellipse canopy), the SAME style as the single tree in v1–v3 — differing only in size and position:
- **Large tree** (right, x=920, scale 1.0) — inherited from v1–v3, unchanged.
- **Medium tree** (left, x=64, scale 0.8) — fills the empty left side of the frame; clear of the house (starts at x=140) and of the figure's path (min x=300).
- **Small distant tree** (middle-right, x=775, scale 0.45, slightly lighter color `#142018` so it reads as distant) — fills the gap between the prayer mat (right edge 732) and the large tree (canopy starts at 826); clear of the figure (max x=620 + prostrating head ~675).
- Rule: trees must not cover text, the figure, the house, or the moon; the frame stays spacious, not crowded. The `draw_tree(d, tx, gy, scale, ss, ...)` function in the engine — add a new tree through this function, don't draw one manually.

### House — minimalist maximalist (v3)
The house stays one and stays minimalist (clean lines, simple shapes), but is much nicer: neat proportions (body 276×190 — v6, ×1.15 from 240×165), an overhanging roof with an edge line + chimney, **two warm glowing windows** (large + small, cross-framed + soft glow), a **paneled door + gold handle + steps**, a **stone path** (3 oval stones) from the door to the front, and a small bush beside the house. Just enough detail — not busy, not empty. The windows remain the only warm light in the landscape.

### Meaningful props (one prop = one idea)
- **Prayer mat** — the place of prayer; always on the ground, never floating.
- **Glowing door** — a metaphor for repentance/the door of forgiveness; light comes out through the door's gap.
- **The word "Allah" in the sky** — large text in the sky for emphasis moments (see §6).
- **Timeline** — a horizontal line + two points (e.g. Isha → Fajr) to explain a time span.
- Don't stack props: at most 2 meaningful props per scene.

### 9:16 composition (v5 — scene on TOP, text at the BOTTOM; v6 — bigger scene, smaller text; v7 — character right above the text)
- **Two zones, no overlap.** Scene zone (top): sky, full moon (r 74, v6), stars, hills, house (body 276×190, v6), three trees (scales 1.08/0.9/0.52, v6), figure (H 600, v6), ground line — **a per-shot ground line (v7), no longer y=1080**: each shot uses its own `ground_y` = the top of its text block − 96 px, so the figure's feet sit ≈ 96 px above the text (prayer mat ≈ 32 px above the text). Text zone (bottom, y 1240–1820): the bilingual text block — large Indonesian text + dalil pill + English subtitle.
- **The text block is CENTERED automatically in the text zone** by the engine (`draw_texts` computes the whole block's height first, then centers it) — consistent across all shots, no manual positioning needed. The `"y"` field in the timeline's `texts` = legacy v1–v4, IGNORED since v5.
- **Text must not cover the figure, house, trees, or moon** — since the zones are already separate, a violation like this means something is wrong in the scene coordinates, not in the text.
- The moon sits in the upper third (usually upper right); stars are scattered, not covering text.
- The bottom edge of the text zone (y=1820) leaves ~100 px from the bottom edge of the frame — safe from the push-in zoom crop (max 1.04×). Do not place text below y=1820.

## 5. MOTION TEXT + SUBTITLE (v2)

- **One idea = one screen.** Don't stack 3 sentences at once.
- Text appears with a **pop**: scale 0.9 → 1.0 + fade over 0.25 seconds, then still. No excessive wobbling.
- **Key phrases BIG, BOLD, ALL CAPS** (example: "MAHA BAIK", "PALING DEKAT"). Sizes in the timeline: key text 84–110 px, regular text 54–64 px (DejaVu Sans Bold) — the engine multiplies everything by `TEXT_SCALE = 0.88` (v6), so what appears is ≈ 12% smaller than the timeline numbers, still clearly readable.
- **One accent word per screen** in gold `#FFD166` (the most important word).
- **Sweep highlight (v2):** behind the accent word, a translucent gold bar that WIDENS from left to right over 0.35 seconds after the pop (starting 0.15 seconds after the text appears). The highlight marks "this is the important word" — don't use it for other words.
- Text appears exactly when the narration says it (audio first, then text follows).
- **Text layout (v5):** the bilingual text block is ALWAYS in the bottom text zone (y 1240–1820), centered automatically by the engine. Don't move text to the middle/top of the frame — that's the v1–v4 layout, already replaced at Ade's request.
- Small dalil pill (a pill showing the scriptural reference — "HR. MUSLIM", "QS. ...") below the key text, displayed size ≈ 30 px (34 × 0.88, v6).
- **Text hierarchy (v2):** large main text → dalil pill → small translated subtitle. Never let all three pile up.

### English subtitle translation (v2)
- Every main text block MAY have `sub_lines` (a list of 1–2 lines of English) — a translation of that segment's narration, shown below the main text/pill.
- Displayed size ≈ 35 px (40 × 0.88, v6; DejaVu Sans regular, not bold), color `#B8C4D8` (dimmer than the main text), auto-fit to a max width of 880 px (v6, previously 1000), fade 0.25 seconds (starting 0.10 seconds after the main text).
- Translations must be ACCURATE and SHORT: one line whenever possible; if long, split into 2 lines at a natural break. Don't translate word-for-word stiffly — prioritize meaning that reads well.
- Example (sujud demo v2): "Tapi saat sujud." → "But in prostration."; "Cari sajadah." → "Look for your prayer mat."
- Default language: English. If another language is needed, just change the contents of `sub_lines` — the engine doesn't change.

## 6. PICTURE — ONE IMAGE ELEMENT PER SHOT (v2)

One shot may have ONE picture element (the `pictures` list in the timeline) that strengthens its idea. All stay in the minimalist stick-figure style — thin lines, night-palette colors, never leaving the reference style.

| Type | Shape | Used when |
|---|---|---|
| `sparkle` | gold 4-point star, gently pulsing | "close" moments / small hope (hook) |
| `path` | dotted trail on the ground behind the walking figure | journey, process, "the road toward..." |
| `beam` | soft light beam from the sky to the prayer mat | sacred moments, sujud, answered prayer |
| `skyword` | big word in the sky ("A L L A H", gold, fades in over 1.5 s) | emphasis moments, peaks of reflection |
| `heart` | gold outline heart, gently pulsing | gratitude, love, warm closing |

Rules:
- `skyword` sits HIGH (y ≈ 270) and at most 110 px in size (v6, previously 96) so it doesn't hit the moon above it (the moon's disc ends at ≈ y 244) or the figure's head below it (the top of a standing head ≈ y 620–700, v7 — depending on the shot's ground_y). Don't put it in the middle of the frame.
- `beam` must be SOFT (low-alpha fill) — if too dense, it swallows the figure. Tested in v2 QA: fill alpha 22, edge alpha 60.
- At most 1 picture per shot; don't stack a picture + a meaningful prop + long text all at once.

## 7. HUMAN MOVEMENT CATALOG (v2)

All common human movements, implemented as poses in the engine (`engine/stick2d.py`, function `joints_for_pose`). One movement = one pose name in the timeline's `keys` key: `{"pose": "ruku", "t": 0.0, "x": 540}`. Transitions between poses interpolate over 0.7 seconds (don't go faster — big pose jumps look broken).

### 7a. Basic movements
| Pose | Shape | Used when |
|---|---|---|
| `stand` | standing upright, breathing ±2 px | still, listening, hook |
| `walk` | walking slowly, legs swinging ±25° (phase) | journey, heading to the prayer mat |
| `run` | running, body leaning, legs/arms swinging wide (phase) | hurrying, racing time |
| `jump` | both feet off the ground, arms up | joyful, jumping — MUST be followed by `stand` (landing) |
| `bow` | bowing ≈ 50°, arms hanging | respect, apologizing, picking something up |
| `lie` | lying horizontally on the ground | sleeping, resting, sick |
| `sit` | sitting on the ground, legs straight forward | sitting relaxed, resting |
| `sit_chair` | sitting on a chair (chair drawn by the engine) | sitting on a chair, studying, waiting |
| `squat` | squatting, knees bent | squatting, picking something up from the ground |
| `kneel` | kneeling on the prayer mat | before sujud, praying on the knees |

### 7b. Prayer movements (complete — previously "not in v1", now IN v2)
The correct rakaat order (rakaat = units of prayer): `takbir` → `qiyam` → `ruku` → `itidal` → `sujud` → `duduk_iftirasy` → `sujud` → `duduk_iftirasy`/`tasyahud` → `salam`. All prayer poses are in profile facing right and ON THE PRAYER MAT (`on_mat: true`).

| Pose | Shape | Notes |
|---|---|---|
| `takbir` | standing, both hands raised to the ears | the opening takbir (takbiratul ihram) |
| `qiyam` | standing, arms folded (right hand over left on the chest) | standing, reciting |
| `ruku` | flat horizontal back, hands on the knees | ruku — the back MUST be flat, not triangular |
| `itidal` | standing upright, rising from ruku, arms relaxed slightly away | rising from ruku |
| `sujud` | forehead + knees + palms on the prayer mat, low back | sujud — head rests on the prayer mat, no face |
| `duduk_iftirasy` | sitting on the left foot, right foot upright | sitting between the two sujud |
| `tasyahud` | like iftirasy, right hand raised (index finger pointing) | final tasyahud |
| `salam` | sitting, head turned to the right | salam — head shifted toward the facing direction |

### 7c. Everyday movements
| Pose | Shape | Used when |
|---|---|---|
| `eat` | sitting, right hand bringing food to the mouth | eating |
| `drink` | standing, right hand raising a glass to the mouth | drinking |
| `read` | sitting, both hands holding a book in front of the chest | reading (the book is shown through text/picture) |
| `write` | sitting, right hand writing low in front | writing, studying |
| `sweep` | standing leaning, both hands holding a broom (broom prop drawn) | sweeping, working |
| `cook` | standing, one arm stirring forward-down | cooking |
| `lift` | knees bent, back straight, both hands holding a box (box prop drawn) | lifting things |

### 7d. Social/emotional movements
| Pose | Shape | Used when |
|---|---|---|
| `wave` | front; right hand waving (wrist-swing phase) | greeting, waving goodbye, calling |
| `point` | profile; right arm straight, pointing forward | pointing at something/text |
| `pray` | front; both hands raised open in front of the chest | praying, pleading |
| `cry` | front; both hands covering the face | crying (pair with `sedih`/`haru` expressions) |
| `laugh` | front; head tilted up, one hand on the belly | laughing (pair with `bahagia`) |
| `dance` | front; arms in a V up, knees lifting alternately (phase) | simple dancing, joyful |
| `shake` | profile; right arm forward-down | shaking hands (one figure; the partner = a second figure in a future version) |
| `hug` | front; both arms open forward | hugging (one figure; the partner = a second figure in a future version) |

### Movement rules
- **Gradual transitions:** change poses through the `keys` key — the engine interpolates over 0.7 seconds. Big movements (standing → sujud) are split into 2 stages (example: `stand` → `kneel` → `sujud`), each stage ≥ 0.7 seconds.
- **Phased poses** (`walk`, `run`, `wave`, `dance`): use `phase0` + `phase_speed` in the pose key (example: `"phase_speed": 0.625` = one step per 1.6 seconds; `"phase_speed": 1.0` = one swing per second).
- **Props drawn by the engine:** chair (`sit_chair`), broom (`sweep`), box (`lift`). Other props (book, glass, food) are NOT drawn — show them through text/picture, not a 3D prop.
- **Two figures:** the v3 engine draws ONE figure per shot. The `shake`/`hug` poses (which need a partner) are implemented as single-figure poses; a real two-figure scene (shaking hands/hugging for real) waits for a future version.
- **Movement neatness:** no limb cut off by the frame or floating without a joint; feet always on the ground except `jump`/`run` (the running cycle) — and `jump` must land in the same shot.

## 8. MOVEMENT — TEMPO & CAMERA
- **Tempo: SLOW and calm.** This is a reflective video, not a busy one.
- **Breathing:** the standing figure rises and falls ±2 px following a sine wave (one breath ≈ 3 seconds).
- **Walking:** slow, legs swinging ±25°, arms in opposite direction, body bobbing slightly. Speed ≈ 60 px/second.
- **Running:** like walking but with a bigger swing + body leaning forward; speed ≈ 140 px/second.
- **Kneeling → sujud:** big movements are split into 2 stages (knees first, then sujud) — each stage ≥ 0.7 seconds, don't jump poses.
- **Camera:** almost still + a very slow **slow push-in** (zoom 1.00 → 1.04 across one scene). No fast zooms, no shaking.
- **Transitions between scenes:** a soft 0.2-second fade (through black). No hard cuts, no fast slides.
- **Twinkling stars:** alpha follows a slow sine, random phase per star.
- **Moon:** full moon, still, with a soft halo + faint craters; it doesn't move. The full moon (v3) replaces the reference's crescent moon — don't draw a crescent again.

## 9. AUDIO & NARRATION
- **Voice:** Oyen's narration (Considerate Bell TTS) — relaxed, warm, slow-paced Indonesian. **Audio is narration ONLY — the title is NOT read aloud.** No title pill inside the video.
  - **Exception (sujud demo v2–v3, at Ade's request 4 Dec 2026):** the narration uses a **young male voice — Exhilarated Drum (`avocado_v2:vg_id_m41`)**, a young Indonesian man, mid-to-low, moderate pacing. Chosen because it is the only Indonesian "Young Adult" voice with moderate pacing (m28 is too fast/enthusiastic; m22 Brave Cloud is Adult + energetic; m21 Masterful Hull is flat/monotone Middle-aged). The voice is chosen per demo — note the voice name + id in the demo notes so Ade can judge and ask for a change.
- **Language:** polite everyday Gen-Z Indonesian ("enak banget", "bentar doang", "cobain aja") — warm, not preachy, not lecturing.
- **Facts/dalil MUST be verified first** before entering the script. Write the source (e.g. "HR. Muslim no. 482") in the demo notes.
- **Render speed:** per-intonation segments (speed 100 calm, 105 excited); pauses [pause] 0.25 s / [short pause] 0.4 s / [long pause] 0.8 s.
- **Subtitles are not audio:** the English subtitle is TEXT on screen only, not read aloud. The narration stays in Indonesian.

## 10. VIDEO STRUCTURE (6 beats — the @genzotwsurga pattern)
1. **Emotional hook (first 3 seconds):** a relatable feeling ("Kapan terakhir kali kamu...?" — "When was the last time you...?", "Ngantuk setelah Isya..." — "Sleepy after Isha...") — NOT the dalil first.
2. **Story/contrast:** past vs present / humans vs Allah / tired vs duty.
3. **The turn:** one principle + dalil (a Quran/hadith reference, e.g. HR./QS.) — the big key text appears here.
4. **Metaphor visual:** one image that carries the idea (glowing door / prayer mat / timeline).
5. **Gentle close:** a question for the viewers + **"Tulis di kolom komentar!"** ("Write in the comments!").
6. **(Not part of this skill)** The original creator's product promo card — do NOT copy it.

## 11. PRODUCTION FLOW
1. **Audio first:** write the script → render TTS per segment → measure each segment's duration (ffprobe).
2. **Timeline:** build `timeline.json` from the audio durations (scene + text follow the audio). Per shot: `figure.keys` (poses), `figure.expr` (expression keys), `figure.speech` (speech windows [t0, t1] from segment durations), `texts[].sub_lines` (English subtitles), `pictures` (1 element per shot).
3. **Render frames:** `engine/stick2d.py timeline.json outdir [--shot N] [--frames...]` → PNG frames → `ffmpeg` to join + audio → MP4 (1080×1920, 30fps, faststart).
4. **QA in 2 rounds:** round 1 — render test frames per expression + per main movement (face readable, movements not stiff/broken, subtitles not overflowing, pictures not hitting text); round 2 — look at the finished video's key frames (mouth-narration sync, expression right for each shot, neat text, nothing floating, no ghosting between scenes). Fix, then re-render the broken parts.
5. Long renders MUST run in the background (nohup + poll the log), not as one long foreground exec.

## 12. HONEST LIMITS v3
- This engine is 2D PIL (lines + text), NOT smooth vector animation — pose changes move through simple keyframe interpolation; big pose transitions can look broken if the duration is < 0.7 seconds.
- SIMPLE lip-sync (opening/closing follows the rhythm of speech, not phonemes) — the mouth doesn't form letters, it only opens while speaking.
- Palette & line thickness are reconstructions from descriptions (not the original pixels — the honest limits are in STUDY.md in the full version). **v3 deliberately departs from the reference in 2 ways at Ade's request: full moon (not crescent) and full blue face + black features** — if Ade finds other differences from the original video, fix them in v3.1.
- One figure per shot — not yet there: dialogue between 2 speaking characters, handshake/hug scenes with two figures (the poses already exist, the partner doesn't), rain, particle effects.
- The complete prayer movements already exist as poses; the full rakaat sequence (2/3/4 rakaat with all transitions) has not yet been tested as one whole video.
- Subtitles are in English for now; other languages just need a change to the `sub_lines` contents.
- Expression posture (v3) is a simple joint offset — not full rigging; on phased poses (walk/run) the offset stays constant, so the swing still dominates.
