# Oyen Stick Figure Shorts — Claude, Muse AI, ChatGPT & Gemini

Make vertical 9:16 stick-figure Shorts: a thin-line blue figure under a full moon, a minimalist house, and big bilingual text (Indonesian + English). Works with Claude, Muse AI, ChatGPT and Gemini.

## Contents

- `oyen-stick-figure-shorts-claude-muse-ai-chatgpt-gemini-v7/` — free core edition (v7): `SKILL.md`, `README.md`, and the render engine `engine/stick2d.py`.

## Free vs complete

This repo holds the free core edition only: the skill instructions + the render engine. The complete edition adds `STUDY.md` + `study/understanding.json` (the full style study of @genzotwsurga) and `demo-sujud-v7/` (a worked demo) — available as the paid version ($2).

## How to use

1. Write the script: feeling-first hook, scriptural reference (dalil) in the middle, closing question + "Tulis di kolom komentar!".
2. Render the audio first (per segment) and measure each segment.
3. Build `timeline.json` from the audio durations, then run `python3 engine/stick2d.py timeline.json frames/` and join with the audio via ffmpeg (1080×1920, 30fps, faststart).
4. QA in 2 rounds: test frames per expression and key movement, then key frames of the finished video.

See `SKILL.md` in the version folder for the full rules.

## More skills from Oyen

- [Stickman World Unstoppable Shorts — Claude, Muse AI, ChatGPT & Gemini](https://github.com/shadowxrimuru/Melek-ilmu-stickman-shorts-claude) (free) — Make vertical 9:16 stickman Shorts with 3D cartoon characters — maths, manners, and motivation, built from the real Melek Ilmu production workflow.
- [Oyen Stick Figure Shorts — Claude, Muse AI, ChatGPT & Gemini](https://github.com/shadowxrimuru/Oyen-stick-figure-shorts-Claude-Muse-ai-cgpt-Gemini-) (free) — Make vertical 9:16 stick-figure Shorts: a thin-line blue figure under a full moon, a minimalist house, and big bilingual text (Indonesian + English).
- [Stickman World Unstoppable Shorts — Claude, Muse AI, ChatGPT & Gemini](https://www.agensi.io/skills/stickman-world-unstoppable-shorts) ($2) — The complete edition of the stickman skill, with the exclusive BONUS-AGENSI.md quick-start guide.
- [Oyen Stick Figure Shorts — Claude, Muse AI, ChatGPT & Gemini](https://www.agensi.io/skills/oyen-stick-figure-shorts-claude-muse-ai-chatgpt-gemini) ($2) — The complete edition of the stick figure skill, with the full style study and a worked demo.
