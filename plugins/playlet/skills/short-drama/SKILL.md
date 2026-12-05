---
name: short-drama
description: Make one episode of an AI vertical short drama (短剧) in Chinese with Buzzy (gpt-image-2 + Seedance 2.0), review it for picture and speech, mix it, and (after Michael says so) post it to TikTok through Chrome. Covers the story bible, a storyboard with a cold-open hook, 3-panel character sheets, one keyframe per clip, single-character shot/reverse-shot clips, J-cut editing, whisper review and the ffmpeg mix. Use when Michael says "开始做 EPn", "make the next episode", "重拍 EPn", works on 《凌晨三点的K线》 / Candles at 3 AM or another playlet series, or says "发到 TikTok" for a finished episode.
---

# short-drama

One episode = about 1:30–1:50 of 9:16 video, Chinese dialogue, no subtitles, made from 8–12 generated clips and cut into 2–5 second shots. The workflow below is the one that produced EP6 of 《凌晨三点的K线》, after five earlier episodes taught what breaks. `references/ep1-5-vs-ep6.md` has the full before/after.

Work in Chinese for everything the audience sees or hears. English is fine for prompts.

## 0. Where things live
- Series data (bible, storyboards, assets, finished cuts): `playlet/<series>/` in the working directory, e.g. `playlet/candles-at-3am/story-zh.md`, `epN/epN-storyboard.md`, `epN/assets/`, `epN/epN-zh.mp4`. Media is git-ignored.
- Generation and editing run in the Buzzy MCP: one project per series (reuse its id), `generate_image` / `generate_video` / `generate_audio`, then `bash` + `export_file` in its Linux sandbox (ffmpeg, faster-whisper, WenQuanYi font at `/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc`). The sandbox cannot read local files: copy this skill's scripts in with Buzzy `write` (or a heredoc in `bash`).
- Asset ids (Buzzy file-service URLs) for every character and location go in the series' memory note, so later episodes reuse them without re-uploading.

## 1. Read before writing
The bible's outline for this episode, the previous episode's storyboard and the memory note (characters, outfits, asset URLs, lessons). Check what the previous episode ended on: the cold open and the ending hook should connect to it.

## 2. Storyboard (`epN/epN-storyboard.md`)
Start from `references/storyboard-template.md`. Three parts:
1. **Generated clips**: raw material, not final order. One location and, for dialogue, **one character per clip**. Each clip lists its lines with rough timings and pauses for the listener's beats.
2. **Edit order**: the cut, shot by shot, interleaving the clips.
3. **Hooks**: a **cold open** of the episode's two sharpest lines (≈4 s) before the title card, and an **ending hook** (an unanswered question or a reveal) before the end card that names the next episode.

Rules that came from failures:
- Two characters sharing an action in one clip (handing over tea, an envelope, a shared table shot) gets refused by Seedance as "copyright". Shoot each side alone and cut between them. Hand inserts of one person are fine.
- No brand names, logos, TV programmes, posters with text or famous places' signage in any prompt or reference image (a "PICASSO" poster and a football match both caused refusals). Say "plain silver aluminium suitcase", not a brand.
- Text that must be readable (phone messages, reports) is added in the edit with drawtext, not generated.

## 3. Assets (gpt-image-2, 1k)
- **Character sheet** for every new character, and a new one whenever a main character changes outfit: 16:9, three panels (bust front, full body front, full body back), plain grey background, "same face, same outfit in all three panels", NO glasses unless the character wears them, no text. For an existing character, pass their original sheet as the reference.
- **Location plate**: 9:16, no people, the episode's colour grade and weather.
- Check every image yourself (download, Read) before using it: face matches earlier episodes, no stray text or logos.

## 4. One keyframe per clip (gpt-image-2, 9:16)
Reference images: the character sheet + the location plate (or a frame grabbed from an earlier clip). The prompt fixes framing, outfit, props, lighting and eyeline ("looks slightly screen-right at someone off-camera"; the other character looks screen-left). Clips of the same set-up share one keyframe. This step is what keeps costume, set and props consistent; check each keyframe before animating it.

## 5. Generate the clips (Seedance 2.0)
Prompt shapes are in `references/prompts.md`. For every clip:
- `image_urls`: keyframe first (`<<<image_1>>>` = "exact scene, framing and look"), then the character sheet(s).
- Times in brackets, each line in quotes in Chinese, "Each line spoken only once".
- Multi-shot clips: "Shot 1 (0-4s) … Shot 2 (4-8s) …" with hard cuts. Good for establishing sequences and inserts.
- Dialogue: "Locked-off … camera still" (camera moves fight the lip sync), "Only one person in frame".
- Ambience as short nouns only ("rain on glass, café murmur"); longer descriptions get read out as English narration.
- Always end with: "Absolutely no burned-in subtitles, no captions, no text on screen. No background music."
- Models: `dreamina-seedance-2-0-fast-260128` (720p) for most clips; `dreamina-seedance-2-0-260128` (standard, 720p) for the cold-open and ending clips. Durations 4–15 s; use only the length the clip needs.
- Submit all clips at once, then poll `get_task`. Make the score at the same time: ElevenLabs `music_v2`, instrumental, a little longer than the cut, "leaves space for dialogue", a hit at the start for the title card.

## 6. Review every clip (`scripts/review.sh`)
In the sandbox: `./review.sh <name> <url>` downloads the clip, makes a 1-fps contact sheet and transcribes it with faster-whisper small. Export the sheets and Read them.
- **Picture**: same face and outfit as the sheet, no glasses appearing, no extra people, no text, no colour artifacts, no dissolve or double exposure between shots of a multi-shot clip (check at 5 fps around each cut).
- **Speech**: every line present, once, in the right words. Use word timestamps to find cut points. Re-check doubtful words with whisper **medium** on just that stretch. Watch 4-syllable words (前未婚夫 once came out as 前未夫).
- Whisper invents text on silence ("请点赞订阅", "Thank you for watching") and garbles strong accents. Confirm with medium before muting or regenerating anything.

## 7. Fix cheaply
- Extra syllable or stumble: cut it from the audio and cover the cut with the other character's listening shot (J-cut, `jseg`).
- One bad line: regenerate a short pickup clip (5–7 s) of just that line from the same keyframe, not the whole clip.
- Dissolve or artifact at a shot change: trim around it.
- A line that is too quiet: raise that segment's volume only.
- Repeated line or English narration: mute that stretch.

## 8. Edit and mix (`scripts/build-lib.sh`, `scripts/mix.sh`)
Copy `scripts/build-lib.sh` and write the episode's edit list as calls to `seg`, `jseg` and `black`; `references/ep6-edit.sh` is a complete worked example. Everything is normalised to 720×1280, 30 fps, 48 kHz stereo, then concatenated.
- Cold open → 0.5 s black → title card (series name 76 px red `0xE03030`, "第N集 · 标题" 30 px grey) → story → end card with the next episode's name.
- Place labels (time · place) at y=140 on the first 3 s of a new location, and message bubbles with drawbox + drawtext.
- Cut every 2–5 s in dialogue. Keep a long monologue only if it holds, and break it with one listener cutaway.
- `mix.sh`: dialogue ×1.6; music ×0.28 starting at the title card, ducked by the dialogue (sidechain threshold 0.015, ratio 6), 3 s fade-out; limiter 0.95; then adjust the gain to about −15 LUFS integrated.

## 9. Final check and hand-off
Check the full cut before reporting: contact sheet at 1 frame / 2 s, a full transcript, full-size frames of the title card and any overlays, and the loudness. Export, download to `playlet/<series>/epN/epN-zh.mp4`, and tell Michael what happens in the episode, what you fixed and what small flaws remain. Update the memory note (asset URLs, lessons) and the storyboard if the cut changed.

## 10. Post to TikTok (only after Michael says "发到 TikTok")
Posting is public, so do it only when he asks for that episode.
1. `scripts/tiktok-copy.sh in.mp4 out.mp4 [kbps]` makes a 2-pass copy under 10 MB (Claude in Chrome uploads at most 10 MB; 530–600k works for 1:45–2:05).
2. In Chrome, open `https://www.tiktok.com/tiktokstudio/upload` and upload the copy to the hidden file input.
3. Write the caption in Chinese: 《series》第N集 · 标题, then one or two lines of hook. Add hashtags: #短剧 #<series> plus 2–3 genre tags, #AI短剧 #shortdrama.
4. Under Show more, turn on **AI-generated content**. Set When to post: Now, and Who can see: Everyone.
5. Post. Don't touch the automatic content-check settings prompt.
6. Confirm the post shows in the Posts list (it starts as "Content under review"), close the tab, and note the view counts of earlier episodes.

## What not to do
- Don't generate English versions or burn in subtitles unless Michael asks.
- Don't let two characters share a generated shot.
- Don't trust a clip you haven't looked at and transcribed.
- Don't rely on an audio reference to fix a character's voice. Seedance follows its timing but still speaks in its own voice (tested in EP6). For true voice consistency you would have to dub every line afterwards with one TTS voice per character, which costs lip-sync accuracy.
