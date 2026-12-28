# Bun style (style preset N, 9:16 + 16:9)

Drawn characters, camera zooms, a flat bright colour per scene, one metaphor per idea, music that changes with the section. 我 is a steamed bun, the program is an orange computer. Michael chose it over the cream cards on 2026-12-27; the first full video was approved on 2026-12-28 (`videos/2026-12-27-claude-code-demo-v2`). **[testing]**: no viewer numbers yet.

**Use it** for a lively lesson of about 1-4 minutes with one real demo. **Use the cream cards** (`template-tutorial`) for long lessons, chapters, code line by line and screen recordings: this template has no chapter bar.

**Format:** `FORMAT` in `content.py`. Make **`"9:16"` first**: Michael wants vertical, because most viewers are on a phone (2026-12-28). `"16:9"` is for a normal YouTube video. Words and scenes are the same, and one voice take serves both:
```bash
cp -R $F $F-wide     # after the voice exists; set FORMAT = "16:9" in $F-wide/content.py, then render.sh and shots.sh there
```
Every scene has its own tall layout, not a crop. In 9:16 the boxes are narrower: chips about 9 characters, cards about 11, prompt tags about 9. The bottom fifth stays empty, because the phone app covers it. Look at `review/` again for each format: a scene that is fine in one can be too tight in the other.

Topic, real demo, approvals, covers, texts, schedule and numbers: same as SKILL.md. Only steps 3-7 change, as below. `$A` and `$V` as in SKILL.md.

## 1. Script + silent preview (Michael approves both together)
```bash
F=avatar-video/videos/<YYYY-MM-DD>-<slug>; cp -R avatar-video/template-bun $F      # then write $F/content.py, pictures in $F/assets/
python3 $F/build.py script && python3 -I $A/preview_timing.py $F
bash $F/render.sh && bash $F/shots.sh       # -> renders/<name>-preview.mp4, SCRIPT.md, review/cards-N.jpg
```
Look at **every** picture in `review/` yourself, run `video-reviewer` on `script.json`, then send the preview and `SCRIPT.md`. Say that the times are estimates and nothing is recorded.

Order that worked: finished result (zoom) → what I did → why the usual way fails (metaphor) → the real prompt → it asks → real result → check it on paper → one more change → the rule to keep → limits → recap → question.

| Scene | For | Clauses |
|---|---|---|
| `zoom` | opening: the finished page, tap, the answer changes | 3 |
| `say` | a character talks, up to 4 chips; `who="bot"` for the program | any |
| `guess` | metaphor: a vague request = darts with a blindfold | 1-2 |
| `prompt` | the whole real prompt, key words light up | any |
| `ask` | it asks up to 3 questions | any |
| `deal` | agreed, it starts working | 1 |
| `cast` | 2-4 people in an example, one of them different | 1-3 |
| `work` | it builds; the real page slides up | 1-2 |
| `sums` | check the numbers on paper, tick them off | 2+ |
| `compare` | two real pages, red frames | 1+ |
| `forget` | metaphor: a new chat wipes the memory | 2 |
| `note` | rules written into a file | 1+ |
| `look` | a limit, and "check it yourself" | 1-2 |
| `recap` | the page to save, at most 5 steps | steps + 1 |
| `end` | one question | 1-2 |
| `html` | something new: `fn(c)` in content.py | any |

Arguments: the first line of each function in `scenes.py`. Worked example: `content.py` in the template.

**Rules**
- One clause = one caption = one movement, at most 22 characters. `<b>` marks the key word.
- An idea without a scene gets a **new metaphor** through `html`: an everyday object doing the same thing. If a second video needs it, move it into `scenes.py`. Don't use `guess` or `forget` twice in one video.
- Not more than two talking scenes (`say`) in a row. A real page or prompt at least every 30 seconds.
- Every number and page comes from a saved run; cut or one-time runs say so in the scene's `note`/`src_`. An invented prompt is labelled `示例`.
- `compare` frames: measure on the picture at 560 px wide, then check them in `review/`. They are the easiest thing to get wrong.
- Screenshots in light mode (`--color-scheme` light, 780 px wide or more).
- `music` only where the section changes: `quirky` for problems, `beat` for doing, `friendly` for checking.

## 2. Voice (only after his yes; say that it calls HeyGen)
```bash
zsh $V/heygen_take.sh $F && python3 -I $V/slow_take.py $F 0.92 && python3 -I $V/build_vo.py $F --dir .voice-heygen-full-0.92
bash $F/render.sh && bash $F/shots.sh       # -> renders/<name>.mp4
```
- One take up to about 4 minutes. If the take was made but not saved, `heygen_take.sh` gets it back by itself (`recover_take.py`). Never make a second take before trying that.
- Nothing is retimed by hand. Every scene is tied to clauses and spoken words, and says how long it needs; `build.py` adds the missing time as a short pause in the voice.
- `WARNING ... needs 2.1 s more`: say more or show less. Don't leave a long hole.
- Changing a picture, a pause or the music needs no new take. Changing a word does.

## 3. Check and hand over
`render.sh` stops on check errors and prints: captions too quick, dark screenshots, black frames, silences, missing sounds, peak level. `build.py` stops on duplicate ids, words the voice doesn't say, and text too long for its box. `too quick` for a caption that is also spoken can stay if it's within 0.3 s; for a label nobody reads out, fix it.

You can't hear it. Tell him the times of: words with two readings (重 chóng/zhòng, 还 hái/huán, 行 háng/xíng), file names, English words, and every pause over 1.5 s.

## Sounds
`music/` is not in git. The effects come from `media-use` (`audio/assets/sfx`, Pixabay licence): copy the eight names in `FX_FILES` (build.py). The three tunes are `quirky.wav`, `beat.wav`, `friendly.wav`: any licensed instrumental you may use, for example from HeyGen's music library. A missing file is left out with a warning.
