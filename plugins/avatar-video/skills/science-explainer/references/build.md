# science-explainer: build reference (style preset K)

A 16:9 video of about 2 min that answers one everyday "how does it work?" question with one moving picture per subtitle: dark space, gold light, one object followed on one journey, after 许先森Ai's "Vibe知识大赏" videos (his fibre-optic video got 59.3K likes). **Use Michael's cloned voice (`"voice": true`) by default**: on 2026-12-06 he asked for it after the silent v1 felt flat, because the voice carries the story's rhythm. `"voice": false` (music + subtitles at a reading pace) stays possible.

Why and what works: `avatar-video/brand/SCIENCE-ANIMATION-PLAYBOOK.md` (read it before the script). Worked example: `avatar-video/videos/2026-12-06-microwave-v2/` (微波炉 v2 with voice, 1:58). The silent first version is `2026-12-06-microwave-sample/`.

The steps are in `../SKILL.md`. This file holds the file formats, the kit and the pitfalls.

## Story, music and timing (learned from the v1 → v2 rebuild)
- Write it as **a chase**: one character (the wave, a photo), a rewind ("我们倒回去"), "跟上它！", every step an obstacle with "可…" and its fix, one analogy carried through (水分子像小小的指南针), "——" cliffhangers, and an emotional last line that returns to the first image. No side trips.
- **`"fly": true`** and a `<div class="cam">` inside every scene: the camera zooms past each scene into the next.
- **`"music"`**: stitch 2–3 catalog tracks at scene starts (driving ~100 BPM for the journey → calm under the history → building for the finale). No single catalog track is long enough with that shape. With a voice it sits at 0.32 and a sidechain ducks it under every word, so it swells in the pauses.
- **`"hits"`** on the 4–5 biggest reveals (`impact-bass-1`, at 0.3), and `B(W("…"))` snaps big pops to the nearest beat.
- **`"hold"`** per scene: with a voice, that much silence is inserted after the scene's last word (`assets/vo.unheld.wav` keeps the original) and its last subtitle stays up, so numbers, zooms and the ending have room. v2 used 0.3–2.5 s (+10.8 s in all).
- Give every scene's elements their own id prefix: the builder stops on duplicate ids (a molecule `#w7` once rotated the wave path `#w7`).

## Build it
Files in the video folder (copy the worked example):
- `anim.json`: `series` (top tag), `voice` (false by default), and `scenes`, each with `lines` (subtitles; mark the keyword with 【】, shown gold), optional `sfx` (an effect at the scene start), optional `hold` (seconds for the picture to finish).
- `scenes.html`: one `<div class="scene" id="scN">` per scene. Kit classes in `../scripts/science_anim_template.html`: `.num` (huge gold glow number), `.big` + `.serif` + `.gold` (headline), `.lbl`, `.tagk` (`.tagk.gold`), `.panel`, `.orb`, `.mol` (water molecule with `.o`, `.h.l`, `.h.r`, `.q` charge labels), SVG paths with `class="stroke"` and `pathLength="1"` for lines that draw themselves.
- `beats.js`: the motion, timed on subtitle words with `W("phrase")`: `pop`, `show`, `hide`, `draw` (an SVG path draws), `count` (a number counts up), `cam` (zoom or move a group), `spin` (wobble back and forth), `pulse`. Start each scene's block with a `// scN` comment: `--upto` cuts the beats there.

**Rule: every subtitle starts something moving.** If a line has no beat, add one or merge the line.

```bash
K=.claude/skills/science-explainer/scripts; S=.claude/skills/voice-video/scripts
python3 -I $K/science_anim.py <folder> --upto 3     # a quick 样片 of the first 3 scenes (silent videos)
python3 -I $S/product_intro_mix.py <folder>          # music ("music" plan, or assets/bgm-src.wav) + effects -> assets/mix.wav
python3 -I $K/science_anim.py <folder> --upto 3     # again, so the page plays mix.wav
python3 -I $S/sync.py <folder> --push
cd <folder> && npx hyperframes check && npx hyperframes snapshot --at ... && npx hyperframes render
```
1. **Sample first** (`--upto 3`, about 30 s). Michael approves the look before the full video: it stops the style drifting, and the full one costs more time.
2. Then drop `--upto` and build the whole video the same way.
3. **With a voice** (the default): build and render with `--placeholder` (and `sync.py --dir .voice-fake --push`) for Michael to approve the script and cards. Then record one take: call HeyGen's `create_speech` (zh, withTimestamps, no model) directly when the HeyGen MCP is connected in this session, save `original_words` as `.voice-heygen-full/words.json` and the audio as `full.raw`, or use `heygen_take.sh`. Run `slow_take.py 0.92` and `build_vo.py`, then `science_anim.py` (applies the holds), `product_intro_mix.py`, `science_anim.py` again, and `sync.py --push`.

**Music:** a light, rhythmic, no-vocal science-documentary track from the HeyGen catalog (`search_audio_sounds`, e.g. "modern cinematic science documentary, curious and rhythmic, minimal synths"; the sample used id `bbafd3cf…`, 65 s, looped). Links expire: download it right away to `assets/bgm-src.wav`. Without a voice the music is the main sound, so it plays at 0.7.

## Pitfalls (sample, 2026-12-06)
- **Reading pace:** without a voice, the builder keeps each subtitle up for 0.6 s + 0.2 s per character, which passes the `line_unread` check. The last subtitle of a scene stays up until just before the next scene.
- **Heavy CSS:** 28 elements with `radial-gradient` triggered `composition_heavy_overlay_count_high` (renders can come out black). Molecules use flat colours with inset shadows; keep gradients and blurs under ~20 elements.
- **Zooms:** don't scale a light object up to fill the screen (it turns the frame white and the subtitle unreadable). Zoom to about 10×, fade it out over the last 0.5 s, and fade the next scene's picture in from 1.35× to 1× at the same time.
- **Frame 0:** the hook question must already be on screen (`pop0`); without it, the first frame is just an oven.
- Text under 28 px fails the type floor (series tag, signature).
- `rotation_pivot_drift` warnings on small molecules are harmless.

## Checking the voice/music balance
```bash
python3 -I - <<'PY'
import subprocess, struct, math, statistics as st
ff = "avatar-video/node_modules/@ffmpeg-installer/darwin-arm64/ffmpeg"; V = "avatar-video/videos/<folder>/assets/"
rd = lambda f: (lambda r: struct.unpack("<%dh" % (len(r) // 2), r))(subprocess.run([ff, "-v", "error", "-i", V + f, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout)
db = lambda x: 20 * math.log10(max(1e-9, math.sqrt(sum(a * a for a in x) / len(x)) / 32768))
v, m, W = rd("vo.wav"), rd("mix.wav"), 4000
sp = [db(m[i:i+W]) for i in range(0, min(len(v), len(m)) - W, W) if db(v[i:i+W]) > -35]
ga = [db(m[i:i+W]) for i in range(0, min(len(v), len(m)) - W, W) if db(v[i:i+W]) <= -35]
print("speech %.1f dB · pauses median %.1f, max %.1f" % (st.median(sp), st.median(ga), max(ga)))
PY
```
On 微波炉 v2: speech −17.9 dB, pauses −25.4 dB, and the hits peaked at −7.3 dB (too loud) until `impact-bass-1` went down to 0.3 (−13.3 dB).
