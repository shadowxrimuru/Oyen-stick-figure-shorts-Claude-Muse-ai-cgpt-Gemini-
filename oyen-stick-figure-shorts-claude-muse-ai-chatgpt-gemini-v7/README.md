# Oyen Stick Figure Shorts — Claude, Muse AI, ChatGPT & Gemini v7

*English edition of v7 — free edition, core skill only.*

A standalone skill for making vertical 9:16 videos in the **stick figure** style of the Instagram account **@genzotwsurga** ("Gen-Z Otw Surga").

**This skill stands alone** — it is not merged with the Oyen skill or the Claude skill. Its character is a 2D thin-line stick figure, not a round 3D head.

## New in v7 (5 Dec 2026, at Ade's request — after watching demo v6)
- **THE CHARACTER STANDS RIGHT ABOVE THE TEXT.** The ground line is no longer in the middle of the frame
  (y=1080, v5–v6) — each shot uses its own `ground_y` = the top of its text block −
  96 px (stepping stones gy+76 + a 20 px gap). The result: the figure's feet sit ≈ 96 px above the text
  when standing/walking, the prayer mat (sajadah) ≈ 32 px above the text when prostrating/sitting. The empty dark
  band between the old ground line and the text is now filled with sky + hills + house +
  trees + figure. The house, trees, and prayer mat still sit on the same ground line —
  nothing floats, no character ↔ text overlap. Text and scene sizes stay as in v6.
- Apart from that, EVERYTHING stays as in v6. **Demo v7:** narration SAME as v6 — a **young male voice — Exhilarated Drum** (`avocado_v2:vg_id_m41`), audio reused byte-identical (31.76 s).
- **BOTTOM TEXT ~12% SMALLER** (`TEXT_SCALE = 0.88` in the engine) — the Indonesian text,
  dalil pill, and English subtitle all shrink slightly but stay clearly readable.
- **TOP SCENE BIGGER & CLEARER** — figure 520 → 600 px (lines 7 → 8 px), full moon
  r 62 → 74 (halo + craters grow with it), minimalist-maximalist house ×1.15
  (body 276×190), trees 1.0/0.8/0.45 → 1.08/0.9/0.52, the sky word "ALLAH" 96 →
  110 px, sparkle r 32, heart r 34, light beam w 210.
- **Engine fix (found in the v6 smoke test):** Pillow 10.2 `rounded_rectangle`
  can raise `ValueError` on certain float coordinate combinations (the "HR. MUSLIM"
  pill crashed) — all `rounded_rectangle` coordinates in `draw_texts` are now rounded to
  int; the crash is verified gone.
- Apart from that, EVERYTHING stays as in v5. **Demo v6:** narration SAME as v5 — a **young male voice — Exhilarated Drum** (`avocado_v2:vg_id_m41`), audio reused byte-identical (31.76 s).
- **NEW LAYOUT — scene/motion graphic on TOP, bilingual text at the BOTTOM.** The scene
  zone (sky, full moon, house, three trees, figure, ground line — v5–v6 at
  y=1080, **v7: a per-shot ground line right above the text**) is at the top of the frame;
  the text zone (large Indonesian text + dalil pill + English subtitle) is at the bottom
  (y 1240–1820), centered automatically by the engine — no overlap between text
  and figure/props. The `"y"` field in the timeline's `texts` = legacy v1–v4, ignored
  since v5.
- Apart from the layout, EVERYTHING stays as in v4. **Demo v5:** narration SAME as v4 — a **young male voice — Exhilarated Drum** (`avocado_v2:vg_id_m41`), audio reused byte-identical (31.76 s).

## New in v4 (4 Dec 2026, at Ade's request — demo v3 rated 98%)
- **THREE trees in the landscape** (previously one) — a big tree on the right (inherited from v1–v3), a medium
  tree on the left (scale 0.8), and a small distant tree in the middle-right (scale 0.45, slightly
  lighter color so it reads as distant); all the same minimalist dark silhouettes,
  filling the frame without hitting the figure, house, moon, or text.
- Apart from the trees, EVERYTHING stays as in v3. **Demo v4:** narration SAME as v3 — a **young male voice — Exhilarated Drum** (`avocado_v2:vg_id_m41`), audio reused byte-identical (31.76 s).

## New in v3 (4 Dec 2026, at Ade's request — demo v2 "udah bagus")
- **FULL BLUE solid face + deep BLACK eyes/brows/mouth** — high contrast, clearly
  readable at small sizes; open mouth during lip-sync = a full black ellipse.
- **Body follows expression** — each expression comes with a body posture (`EXPR_POSTURE`
  in the engine): sad slumped, happy chest open + arms raised, tired
  bent over, khusyuk bowed and relaxed, asking with head tilted + hand raised.
  Does not apply to the `sujud`/`ruku`/`lie` poses (their shapes are fixed).
- **FULL moon** (not crescent) + soft halo + faint craters — deliberately different
  from the reference so it isn't too similar.
- **Minimalist-maximalist house** — 2 warm glowing windows + glow, paneled door
  + gold handle + steps, chimney, stone path, small bush.
- **Demo v3:** narration SAME as v2 — a **young male voice — Exhilarated Drum**
  (`avocado_v2:vg_id_m41`), audio reused byte-identical (31.76 s).

## New in v2 (4 Dec 2026, at Ade's request)
- **13 facial expressions** (netral, senyum, bahagia, tenang, khusyuk, haru, rindu, syukur, sedih, terkejut, lelah, semangat, bertanya) — eyes + brows + mouth, documented in SKILL.md §2.
- **Living eyes + mouth:** automatic blinking + simple lip-sync following the narration (mouth opens while speaking, closes during pauses).
- **Better motion text:** gold sweep highlight behind the accent word; text hierarchy (main → dalil pill → subtitle).
- **English subtitle translation** (`sub_lines` in the timeline, shown at ≈ 35 px, dim color).
- **One picture per shot:** sparkle, footsteps, light beam, the word "ALLAH" in the sky, heart.
- **Complete human movement catalog — 33 poses:** basic moves (standing, walking, running, jumping, bowing, lying down, sitting, sitting on a chair, squatting), the complete prayer movements (takbir, qiyam, ruku, i'tidal, sujud, duduk iftirasy, tasyahud, salam), everyday moves (eating, drinking, reading, writing, sweeping, cooking, lifting things), social/emotional moves (waving, pointing, shaking hands, hugging, praying, crying, laughing, dancing). The chair/broom/box props are drawn by the engine.

## Package contents
- `SKILL.md` — the full rules: character, expression catalog + body language, eyes/mouth + lip-sync, night visuals (full moon r 74, minimalist-maximalist house 276×190, three trees v4/v6), layout v5 (scene on top, bilingual text below) + v6 (text ×0.88, bigger scene) + v7 (character right above the text, per-shot ground_y), motion text + subtitle, picture, human movement catalog, audio, video structure, production flow.
- `engine/stick2d.py` — the 2D renderer (Python + PIL): night sky, full moon, stars, hills, new house, three trees, blue-faced stick figure with black features (33 poses + expression postures), prayer mat, motion text pop + sweep highlight in the bottom text zone, subtitle, picture, slow push-in, fade.

## Free vs full version
- This free version contains the core skill only: `SKILL.md` + `engine/stick2d.py`.
- The full version adds `STUDY.md` + `study/understanding.json` (the @genzotwsurga analysis) and `demo-sujud-v7/` (the complete example demo) — available as the paid version ($2).

## How to use
1. Write the script (emotional hook first, dalil in the middle, closing question + "Tulis di kolom komentar!" — "Write in the comments!").
2. Render the audio first (per segment; the voice is chosen per demo — note the voice name + id in the demo notes), measure each segment's duration.
3. Build `timeline.json` from the audio durations (scene + text follow the audio): `figure.keys` (poses), `figure.expr` (expressions — body posture follows automatically), `figure.speech` (speech windows), `texts[].sub_lines` (subtitles), `pictures` (1 per shot).
4. `python3 engine/stick2d.py timeline.json frames/` then join with audio via ffmpeg (1080×1920, 30fps, faststart).
5. QA in 2 rounds: round 1 — test frames per expression + per main movement (blue face + black features readable, body follows expression, full moon visible, new house neat, three trees visible and not hitting anything, bilingual text in the bottom zone and not covering the scene, **character standing right above the text — feet/prayer mat close to the text, no wide empty band, nothing floating**); round 2 — the finished video's key frames. Fix flaws, re-render.

## Style traits (summary)
- Always night: navy sky, full moon, stars.
- Thin-line figure in light blue (#8FD8FF), full blue face, black eyes + mouth; second figure beige (#EAD9A8).
- One idea = one screen; big capital key text, one gold accent word (#FFD166) + sweep highlight.
- Slow movement: breathing, slow walking, kneeling, sujud. Camera almost still + slow push-in.
- Show the thing (prayer mat, door, timeline); nothing floats (except `jump`, which must land in the same shot); neat characters.

## v7 limits
- 2D PIL renderer: big pose transitions need ≥0.7 seconds or they break.
- Simple lip-sync (opening/closing follows the rhythm of speech, not phonemes).
- Palette & line thickness are reconstructions from descriptions (the honest limits are in STUDY.md in the full version). v3–v7 deliberately depart from the reference: full moon (not crescent), full blue face + black features, three trees (the reference has one), and the v5 layout (scene on top, text below — the reference puts text in the middle of the frame).
- One figure per shot — not yet there: dialogue between 2 speaking characters, handshake/hug scenes with two figures (the poses already exist, the partner doesn't), rain, particles.
- The complete prayer movements already exist as poses; the full rakaat sequence has not yet been tested as one whole video.
