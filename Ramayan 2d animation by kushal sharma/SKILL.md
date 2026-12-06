---
name: "ramayan-2d-animation-by-kushal-sharma"
description: "Ramayan 2D Animation by Kushal Sharma — Universal 2D cutout/storybook animation skill with articulated character rigs, painterly backgrounds, continuous narration, word-level caption synchronization, and -14 LUFS audio mixing (rendered to 9:16 or 16:9 MP4)."
---

# Ramayan 2D Animation by Kushal Sharma

Created and branded for **Kushal Sharma**. A complete 2D cutout/storybook animation studio pipeline featuring articulated character rigs (`char_rig.py`), painterly 2D environments (`draw_backdrop`), continuous narration (`tts_vo.py` + `align.py`), word-level Devanagari/multilingual captions, and `-14 LUFS` sidechain-ducked audio (`sfx.py` + `audio_mix.py`).

Use it when the user asks for a GrowKaz cutout scene, a "born as" style story, a western, crime or historical life story in this look, or to recreate the 20-second Silas scene.

## Bundled files (use these instead of writing from scratch)
- `scripts/engine.py`: the core kit. Drawing helpers, the parametric character rig (`CAST`, `POSES`, `EXPR`, `character()`), modern sets (apartment, office, street, dinner, stage, rooftop), western accessories (stetson, bandana, holster, sheriff star), icons and every overlay (tag, stamp, bubble, caption, card, counter, bigword, arrow_label).
- `scripts/scene.py`: the original 20s Silas western scene, plus the western buildings, mountains and silhouette horse rider.
- `scripts/align.py`: `python3 align.py script.txt voice.mp3 [part2.mp3 ...] [--fix-gaps]` makes `timing.json` (sentence + 2–5 word caption chunk times across English, Hinglish, and Devanagari). Use `--fix-gaps` to trim unintended >0.35s silences down to natural 0.14s transitions without clipping speech.
- `scripts/sfx.py`: builds `sfx.wav` from either a shot list (`TIMING=timing.json python3 sfx.py`) or a generic `events.json` (`python3 sfx.py events.json [dur] --ambience wind|rain|fire|water|cosmic|room`), with storytelling foley (`chime`, `shimmer`, `thunder`, `subdrop`, `splash`, `clang`, `arrow`, `riser`, `whoosh`, `pop`, `thud`, `boom`).
- `scripts/audio_mix.py`: mixes `voiceover` + `sfx.wav` + `music` (or generates a 4-stage emotional underscore bed via `--mood epic|emotional|mysterious|playful`) with `sidechaincompress` ducking and `loudnorm=I=-14`, and runs mandatory narration continuity QC.
- `examples/money_explainer.py`: a full narrated explainer (two voiceover parts, about 45 shots), with a `Shot` class driven by `timing.json`, `C()` character placement, gestures, talking mouths and `speech()` bubbles. Run `TIMING=timing.json python3 money_explainer.py 1 qc|full`.
- `examples/dustwater_western.py`: a 30s multi-character western with sound effects built in. Run `python3 dustwater_western.py qc|full`.
- Requirements: `pip install pycairo numpy pillow edge-tts` and ffmpeg. Default font is Poppins (any bold sans works).

Pipeline for a narrated video: generate or align voiceover → write a shot list modeled on `money_explainer.py` → QC contact sheet → full render → `sfx.py` → mix (SFX ducked at about 0.35–0.45 under the voice, then `loudnorm=I=-14`).

## Rules
- **Original characters only.** Never draw a game, film or TV character (no Arthur Morgan, CJ and so on). Invent a character with the same archetype (drifter cowboy, street kid, gang boss) and an original name.
- **Default output is 9:16 vertical (1080x1920)** at 30fps, H.264 CRF 18 `-preset veryfast`, yuv420p for Shorts/Reels/TikTok. Characters framed vertically at ~60–70% height with centered composition and clear margins. (Use 16:9 1920x1080 only if specifically requested).
- **Voiceover by default:** Always synthesize or align clear narration audio, ducking SFX beneath the spoken track.
- Always render QC stills (a 2x2 contact sheet) and look at them before the full render. Fix overlaps and off-screen elements, then render.

## Style bible
**Characters (adults)**
- About 7 heads tall, with the head slightly oversized. Mitten hands (circles).
- Outline is dark brown `(0.17,0.11,0.09)` at about 3.2px, never pure black. Round joins.
- Each part is a base fill plus ONE hard-edged shadow tone, clipped to the shape on the side away from the light. No gradients and no textures on characters.
- Face: jaw curve, almond eyes with dark pupils, HEAVY brows (thick round-cap strokes, which carry the emotion), nose as a shadow wedge, a translucent stubble patch, a mustache stroke.
- Detail comes from costume construction: vest, satchel strap, belt with a gold buckle, holster, bandana, a hat as its own layer with a band.
- Every character needs a unique silhouette (hat shape, build, signature color).
- Kids are optional chibi versions: big round head, dot eyes, tiny body.

**Rig layers (draw order):** legs and boots → back arm (shoulder, elbow) → torso shirt → vest panels → strap and belt and holster → neck and bandana → head (ears, face, stubble, nose, eyes, brows, mouth, hair) → hat → front arm. Arms are two segments: `rotate(a1)` at the shoulder, then translate by the upper-arm length and `rotate(a2)` at the elbow. Poses are dicts of angles keyframed with smoothstep.

**Idle motion (always on):** breathing via torso scale `1 + sin(t*2.1)*0.012`, head bob of about 1.6px, a slow head sway of about 0.025 rad, blinks of 0.14s every 3–4s, and a short glance with a brow raise when an overlay appears. Gestures (hat tip, point, wave) take 0.45s to ease in, hold, then 0.45s to ease out.

**Sets:** a sky gradient (3 stops), a sun or moon with a big radial bloom, soft clouds made from circle clusters, 2 mountain ridges, a midground set (false-front western buildings with lit yellow windows, porches and signs), a gradient ground with grass tufts, and a prop or two (barrel, crate).
Mood palettes:
- Dusk: `#3d2a5c → #c4566a → #f6a65a`, mountains `#7d4a72` / `#a65a6a`.
- Night: navy `#141a3a → #2b3566`, a moon, yellow windows, campfire glow.
- Day: `#7fb6e6 → #cfe6f5`, white clouds, green or tan ground.
- Interior: warm browns with a lamp bloom.
Always add drifting dust particles (about 90, alpha pulsing) and a vignette (radial, 0.55–0.7).

**Camera:** every shot has a slow push-in (zoom 1.0→1.13 with smoothstep across the shot) plus a slight drift. Parallax: wrap each layer in `layer(depth, fn)`, which scales by `1+(z-1)*depth` around a focus point and offsets x by `t*6*depth`. Use depth 0.05 for stars, 0.1 for sun, 0.15 for clouds, 0.25 and 0.4 for mountains, 0.6 for town, 0.85 for ground, 1.0 for the character.

**Overlays (the explainer layer):** all pop in with back-out easing (`c=2.2`, about 0.28s), slightly rotated (±0.03–0.08 rad), with a soft drop shadow, in Poppins Bold.
- **Name tag:** a white rounded rect, a 4px outline, a bold 38px title and a grey 20px subtitle ("SILAS / the drifter"). Place it beside the character, not on the face.
- **Stamp:** red double-border box on a cream fill ("BOUNTY $2,500", "SAVED", "ROBBED").
- **Stat rating:** white label plus 5 gold stars that pop in one by one 0.12s apart ("GRIT RATING").
- **Speech bubble:** a white pill with a tail pointing at the mouth and typewriter text over 1s. It shrinks out at the end.
- **Year or age tag:** "1899", "ABOUT 14".
- Also available: hand-drawn arrows with labels, chalkboards, parchment notes, maps, polaroids, a viewer comment box.
- Make sure overlays never overlap each other or the character's head; check this in QC.

**Transitions:** 0.4s fade through black between shots, a 0.5s fade-in at the start and 0.6s fade-out at the end. Silhouette shots (a near-black `(0.08,0.05,0.1)` figure against a giant sun) work for dramatic beats and endings.

## Core helpers (implement these first)
```python
def ease(t): t=clamp(t); return t*t*(3-2*t)
def back_out(t): t=clamp(t); c=2.2; return 1+(c+1)*(t-1)**3+c*(t-1)**2
# scale guard: cairo errors on scale 0 -> c.scale(max(s,0.001), max(s,0.001))
def shade(c, path_fn, shadow_fn, base, dark):
    path_fn(); c.set_source_rgba(*base); c.fill_preserve()
    c.save(); c.clip(); shadow_fn(); c.set_source_rgba(*dark); c.fill(); c.restore()
    path_fn(); c.set_source_rgb(*LINE); c.set_line_width(3.2); c.stroke()
```
Colors are RGBA tuples from a `hexc()` helper. Always use `set_source_rgba(*col)` for them (`set_source_rgb` with 4 values throws).

Frame loop: build a `cairo.ImageSurface(FORMAT_RGB24, W, H)` per frame and write `surf.get_data()` to an ffmpeg stdin pipe using `-f rawvideo -pix_fmt bgra -s WxH -r 30 -i -`. Add a stills mode (`python3 scene.py x 3 8 12.5 17`) that writes PNGs for QC. A 20s 1080p render takes about 50s.

## Workflow
1. **Intake:** get the character concept, setting, length (default 20s), aspect ratio, and any narration script or voiceover file. If a voiceover is given, transcribe it for timestamps and cut the shots to the sentences.
2. **Shot list:** 3–8s per shot. For each shot write the set, mood palette, character pose and gesture, overlays with their pop times, and the transition. Classic arc: epic silhouette open → name tag intro → stat or stamp jokes → speech bubble line → silhouette ride-off.
3. **Build** `scene.py` in the working directory from the style bible and helpers above: palette, `character(c,t,blink,pose)`, set functions, overlay functions, `pose_at(t)`, one `shotN(c,t)` per shot, and `frame(i)` with fades.
4. **QC:** render 4 stills into a 2x2 contact sheet, view it, and fix scale, placement and overlaps.
5. **Render** the MP4. If there's a voiceover or music, mux it with `ffmpeg -i video.mp4 -i audio.m4a -c:v copy -c:a aac -shortest`, with music ducked about 14dB under the voice.
6. **Deliver** with SendUserFile and a one-line caption (resolution, fps, length, audio or no audio).

## Reference scene: "Silas" (20s)
- **0–15s, dusk western town.** Hotel, Saloon, Bank and General buildings. Silas is centered at scale 1.45 with his feet at y=1045. He keeps hands on hips (back arm 0.38/-1.25, front arm -0.38/1.25).
  - 1.2s: name tag "SILAS / the drifter" at (560,380).
  - 4.0s: stamp "BOUNTY $2,500" at (1430,300), with a glance and brow raise from 3.8 to 5.6s.
  - 5.3s: "GRIT RATING" and 5 stars at (1500,160).
  - 7.2–9.3s: hat tip (front arm to -2.5/0.55, hat rotates -0.13, smile).
  - 10.6–14.4s: speech bubble "This town ain't big enough." at (560,150), with stern brows.
- **15–20s:** silhouette rider on a walking horse (sine-driven legs, body bob) crossing in front of a giant setting sun, with fence posts scrolling past, a "1899" tag, and a fade-out.


---

## Universal Storytelling, Continuous Narration & Retention Pacing

This skill adapts to **any genre and duration** (15s, 30s, 60s, 90s, 2–3+ min): mythology, folklore, Panchatantra, history, children's stories, motivational, fantasy, or educational. Select visual motifs (curtains, portals, split-screens, shadow projections) only when they serve the script.

### 1. Continuous Voiceover Flow (CRITICAL)
- **Generate narration in continuous passages** (single-pass TTS for the whole script or multi-paragraph block), NOT as isolated per-sentence MP3s with artificial gaps.
- **Line breaks in a script are for readability only**—never treat newlines or punctuation as automatic silence.
- **Pause guidelines** (use intentionally for story impact, never 1–1.5s after every sentence):
  - Normal sentence transition: `0–0.2s`
  - Natural breathing / thought transition: `0.2–0.35s`
  - Change in narrative beat: `0.3–0.5s`
  - Dramatic revelation: `0.5–0.8s`
  - Major emotional/suspenseful moment: `0.8–1.2s` (only when justified)
- If TTS segments are generated separately, trim trailing/leading silence and run `python3 align.py script.txt voice.mp3 --fix-gaps` to tighten unintended >0.35s gaps down to ~0.14s without clipping words.

### 2. Retention-Driven Pacing & Visual-Audio Sync
- **Opening (0–3s):** Lead with the strongest curiosity gap, paradox, stakes, or visceral close-up. Skip lengthy introductions.
- **Development:** Every sentence advances the story; change shot framing, camera zoom/pan, expression, or visual element every **3–5 seconds**.
- **Climax & Ending:** Build anticipation via music swell + SFX + visual reveal; never wait for a sentence to finish before starting the next visual beat. End with a clear emotional/philosophical payoff.
- **Captions:** Use `highlight_caption()` from `engine.py` for 2–5 word rhythmic chunks with keyword highlighting (`hi_col` or `italic_kw=True`) and `zone='top'|'bottom'` safe placement.

### 3. Audio Continuity, Mixing & Mandatory QC
- **Music Arc:** Continuous 4-stage underscore (Hook drone/motif → Setup pulse → Climax swell → Resolution fade). Never cut music abruptly between scenes.
- **SFX Layering:** Combine subtle environmental ambience (`wind`, `rain`, `fire`, `water`, `cosmic`) + action foley (`whoosh`, `chime`, `thunder`, `subdrop`, `clang`, `arrow`) synced to visual peaks.
- **Mixing:** Always use `python3 audio_mix.py --vo voice.mp3 --sfx sfx.wav --mood <mood>` (sidechain-ducks music ~15 dB under speech and normalizes to `-14 LUFS`).
- **Mandatory Audio QC before export:** Verify continuous narration flow (no repeated >0.55s dead air), unclipped word boundaries, clear voice-over-music separation, and synced SFX.

### 4. Reusable Universal Visual Toolkit (`engine.py`)
- `highlight_caption(...)`: Keyword-highlighted 2–5 word narrative captions.
- `portal_inset(...)`: Pop-in circular inset for flashbacks, thoughts, or parallel worlds.
- `split_screen(...)`: Parallel-timeline divider with glowing center orb.
- `curtain_outro(...)`: Optional theatrical closing curtains.

### 5. Word-Level Caption Synchronization (Zero Lag)
- **Never use sentence-level proportional interpolation when word-level timestamps are available.**
- Generate continuous TTS via `python3 tts_vo.py script.txt --voice <voice> --rate <rate> --out voice_raw.mp3 --words words_raw.json` (uses `boundary="WordBoundary"` to capture exact word offsets).
- Align & tighten unintended silences via `python3 align.py script.txt voice_raw.mp3 --words words_raw.json --fix-gaps`, which remaps every word timestamp after gap removal, builds 2–5 word chunks from actual spoken word boundaries (with a `-0.05s` anticipation lead), and runs automated **Caption QC** (`verify_caption_sync`).

### 6. Story-Specific Visual Planning & Layered Scene Density
Before writing rendering code, map every narration beat into a **visual storyboard** specifying:
1. **Foreground:** Pillars/arches (`fg_pillars_arch`), swaying foliage (`fg_foliage`), silhouettes, embers/particles.
2. **Midground:** Characters with purposeful gestures/expressions + story props (weapons, armor, bowls, scrolls, thrones).
3. **Background:** Layered parallax landscapes, architecture, drifting clouds (`moving_clouds`), volumetric light rays (`light_rays`).
4. **Visual Variety (every 3–5s):** Alternate between dramatic close-ups, wide establishing shots, two-character interactions, object close-ups, portal insets, and silhouettes—never repeat the exact same static framing across consecutive scenes.

### 7. Premium Illustrated 2D Cutout Art Direction (Replaces Basic Geometric Puppets)
- **Never represent main characters or rich environments solely with primitive `rrect()` / `arc()` geometry.**
- **Illustrated Asset Foundation:**
  1. Generate **character designs** via `image-generator` on a flat, uniform solid studio background (`#FFFFFF` pure white or `#FF00FF` magenta) in a cohesive **2D hand-drawn storybook / Indian miniature-inspired cutout style** (organic proportions, expressive eyes, ornate crowns/jewelry, layered fabric folds, warm rim lighting, refined ink outlines).
  2. Key characters into clean RGBA PNG sprites using `python3 scripts/art_pipeline.py key raw_char.png char_rgba.png`.
  3. Generate **painterly 2D environments** (9:16 vertical backdrops for palaces, forests, battlefields, mountains) with rich architectural/foliage detail and atmospheric depth.
  4. Animate in `engine.py` using `draw_backdrop()` (camera push-in, pan, parallax), `draw_sprite()` (organic breathing, subtle sway, entrance/exit, scale/flip), `light_rays()`, `moving_clouds()`, `fg_foliage()`, `portal_inset()`, and `highlight_caption()`.

### 8. Universal Articulated Character System (`scripts/char_rig.py` + `CHARACTER_STYLE_BIBLE.md`)
- **Use `draw_character()` from `scripts/char_rig.py` for articulated, expressive 2D characters** that share a unified animated-series look (soft gradient cel-shading, delicate `#3A241B` outlines, expressive anime-storybook eyes with auto-blinking & pupil gaze, talking mouth animation, and 2-segment arm/leg articulation for `walk`, `run`, `fly`, `fight`, `kneel`, `embrace`, `offer`, `explain`, `vow`).
- **Consistent universe, distinct identities:** Built-in presets (`rama`, `lakshman`, `hanuman`, `ravana`, `sita`) plus `CharacterSpec` for any genre (historical, Panchatantra, fantasy, modern).
- **Hybrid studio pipeline:** Composite `draw_character()` rigs onto painterly `image-generator` 2D backgrounds (`draw_backdrop`) with `light_rays()`, `moving_clouds()`, `fg_foliage()`, word-level `highlight_caption()`, and `-14 LUFS` `audio_mix.py` audio.
