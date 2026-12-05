---
name: short-drama
description: Make AI vertical short dramas (短剧 / 微短剧 / playlets) from idea to posted episode - plan a new series (premise, characters, episode arcs with hooks), write each episode as a storyboard with a 3-second hook and an ending cliffhanger, build character sheets, location plates and one keyframe per shot with an image model, generate the clips with a video model (Seedance 2.0 through Buzzy by default), review every clip for face, outfit, text and speech, fix the bad seconds cheaply, lock each character to one voice with speech-to-speech, cut and mix the episode with ffmpeg, and post it to TikTok (or another platform) after the user approves. Use when Michael asks for a new short drama / 短剧 / playlet / micro-drama series, says "开始做 EPn", "next episode", "重拍 EPn", works on any playlet series in playlet/, or says "发到 TikTok" for a finished episode.
---

# short-drama

A short-drama episode is 60–110 seconds of 9:16 video. It opens with a hook in the first 3 seconds, has a small turn every 20–30 seconds, and ends on a cliffhanger. It is made from 8–14 generated clips cut into 2–5 second shots. This skill covers a whole series: planning it once, then the same pipeline for every episode.

```
series:   premise → characters → episode arcs (hook + cliffhanger each) → story bible
episode:  storyboard → assets → keyframes → clips → review → fixes → edit + mix → final check → post (after approval)
```

Write everything the audience sees or hears in the series' language (Chinese by default). Prompts to the models can be in English, with dialogue quoted in Chinese.

## 0. Tools and folders
- **Data**: `playlet/<series>/` in the working directory: `story.md` (bible), `epN/epN-storyboard.md`, `epN/assets/`, `epN/epN.mp4`. Media files are git-ignored.
- **Generation**: the Buzzy MCP (`list_model` → copy model ids, resolutions and durations exactly; `generate_image`, `generate_video`, `generate_audio`, then `get_task`). Keep one Buzzy project per series and reuse its id.
- **Editing**: Buzzy's sandbox (`bash`, `write`, `export_file`) has ffmpeg, faster-whisper and a CJK font (`/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc`). The sandbox can't read local files, so copy this skill's `scripts/` in with `write`. Export results and download them with `curl`.
- **Memory**: keep a note per series with character and location asset URLs, outfits per episode, which episodes are posted, and new lessons. Later episodes reuse the assets without regenerating them.
- Any model can be swapped (Kling, Veo, Wan, Nano Banana). The rules below are about the method, not one model.

## 1. Plan a new series (once)
Fill `references/story-bible-template.md` and get the user's OK before making any media:
- **Premise in one line** with a clear want, an obstacle and a stake. Short drama needs conflict from the first episode; there's no time for slow world-building.
- **4–7 characters**, each with a look (age, face, hair, signature outfit), a voice (accent, way of speaking), a secret or want, and the episode where it pays off.
- **Episode arcs**: per episode, 3–5 beats, the cold-open line, the ending cliffhanger, and the locations needed. Plant clues early and pay them off later (keep a plant/payoff table).
- **Visual style**: colour grade per mood (for example cool night vs warm flashback), recurring props, title-card style.
- Plan 2–6 locations per episode and reuse them across episodes, since every new location costs a plate and adds consistency risk.

## 2. Storyboard an episode
Write `epN/epN-storyboard.md` from `references/storyboard-template.md`. Follow `references/hooks-and-pacing.md`:
- **Cold open (0–3 s)**: the sharpest line, image or reveal of the episode, before the title card. Start in the middle of conflict.
- **A turn every 20–30 s**: a new fact, a threat, a reversal or an emotional break.
- **Cliffhanger**: end on an unanswered question or a reveal. The end card names the next episode.
- The storyboard has two lists:
  - **Clips**: what to generate. One location per clip, and **one speaking character per dialogue clip**. Two characters sharing an action in one generated shot gets refused or puts lines on the wrong face, so each side of a conversation is a separate clip.
  - **Edit order**: shot by shot, interleaving the clips (shot/reverse-shot, reaction cutaways, inserts).
- Each shot gets framing (特写/近景/中景/全景), camera (固定, slow push-in, tracking), action, line and duration. Dialogue shots keep the camera still.
- Text the audience must read (phone messages, documents, screens) is added in the edit, not generated.

## 3. Assets (image model, checked before use)
- **Character sheet**: 16:9, three panels (bust front, full body front, full body back), plain background, "same face, same outfit in all three panels", no text. Make a new sheet whenever a main character changes outfit, using the original sheet as the reference so the face stays the same. Keep one outfit per character per episode.
- **Location plate**: 9:16, no people, the episode's grade, time of day and weather.
- **No brands, logos, real posters, TV shows, artworks or famous signage** in prompts or images. They trigger copyright refusals. Describe the item generically ("plain silver aluminium suitcase").
- Download and look at every image: does the face match earlier episodes, are there stray glasses, text or extra people?

## 4. Keyframes (one per set-up)
Before animating, draw a 9:16 keyframe for each set-up with the image model, passing the character sheet and the location plate as references. It fixes composition, costume, props, lighting and eyeline. For a conversation, one character looks screen-right and the other screen-left, with the background on the matching side. Clips with the same set-up share a keyframe. Fix a bad keyframe now; fixing a bad clip later costs far more.

## 5. Generate the clips
Use the prompt shapes in `references/prompts.md`:
- **References**: keyframe first (`<<<image_1>>>` = "exact scene, framing and look"), then the character sheet(s), then a location plate if needed.
- **Timed beats**: "(0-4s) …" for each beat, each line quoted, and "Each line spoken only once."
- **Multi-shot clips** ("Shot 1 (0-4s) … Shot 2 …", hard cuts) work well for establishing sequences and inserts. Keep dialogue clips single-shot, with "Locked-off, camera still" and "Only one person in frame".
- **Ambience** as 2–4 short nouns. Long descriptions get spoken as narration.
- **End every prompt** with "Absolutely no burned-in subtitles, no captions, no text on screen. No background music."
- **Length**: only what the clip needs (4–15 s).
- **Model**: a fast model for most clips, the higher-quality one for the cold open and the cliffhanger.
- Submit all clips together, and make the score while they render (instrumental, slightly longer than the cut, "leaves space for dialogue", a hit at the start for the title card).
- On a new series, test the hardest clip first (a long line, an action, a new character). That way a refusal or a weak model shows up before the whole episode is spent.

## 6. Review every clip
`scripts/review.sh <name> <url>` makes a 1-fps contact sheet and a transcript with word timestamps. Export and look at every sheet. Check against `references/failure-modes.md`:
- **Picture**: same face and outfit as the sheet, no glasses or extra people appearing, no text, no colour artifacts, no dissolve or double exposure where a multi-shot clip changes shot (check those cuts at 5 fps).
- **Speech**: every line present, said once, with the right words and the right speaker. Check doubtful words, and every 4-character word, with whisper **medium** on just that stretch.
- Whisper invents text on silence ("请点赞订阅", "Thank you for watching") and garbles strong accents. Confirm with medium before you mute or regenerate anything.

## 7. Fix only the bad seconds
| Problem | Fix |
|---|---|
| Stumble or extra syllable | Cut it from the audio and cover the cut with the other character's listening shot (J-cut) |
| One wrong or garbled line | A 5–7 s pickup clip of just that line from the same keyframe |
| Dissolve, artifact or glitch at a shot change | Trim around it |
| Line repeated, or narration added | Mute that stretch |
| Line too quiet | Raise that segment's volume only |
| Wrong outfit, face or set | Regenerate with a frame from a good clip as the reference |
| Copyright refusal | Remove the brand or famous item, or split two people into separate clips |

## 7b. Lock each character's voice (every episode)
Seedance gives the same character a slightly different voice in every clip, and an audio reference doesn't fix it (it only follows the reference's timing). The fix creators use is **speech-to-speech re-voicing**: keep Seedance's performance and timing, and swap only the voice for a fixed one per character. The words and the timing stay the same, so lip sync is unchanged. In our EP6 test, the lowest speaker similarity between two clips of the same character rose from 0.73 to 0.87, the timing stayed within 20 ms, and whisper heard the same words before and after.
1. **Voice cast (once per series)**: for each speaking character, cut 10–20 s of their best, cleanest lines from the first episode (or a TTS voice the user picks), and clone it with HeyGen `clone_voice` (name `<series>-<character>`, language zh). Wait until `list_voices` shows ACTIVE. Write the voice ids into `story.md` and the series memory, and reuse them in every episode.
2. **Convert**: after step 7, extract each dialogue clip's audio (mono wav), export it, and run HeyGen `convert_speech` with that character's voice id and `removeBackgroundNoise: true`. Each call returns a wav of the same length. One clip shows one speaker, so one call per clip is enough.
3. **Room tone**: the converted voice is dry. Make one ambience bed per location (`generate_audio` sound_effect, 30 s, "<place> room tone, no voices in focus, no music, loopable") and put it under every clip of that scene, so the background doesn't change at every cut either.
4. `scripts/voice-lock.sh <clip.mp4> <converted.wav> <roomtone>` matches the original loudness, lays the bed at −24 dB and writes `<clip>-v.mp4`. Move it over the clip, then run the edit list as usual.
5. **Check**: transcribe the converted clips with whisper medium (the words must match), and run `scripts/voice-check.py <character> <wavs…>` (resemblyzer speaker similarity). Same character, every pair at about 0.85 or above. A clip still below about 0.80 gets converted again, or its line gets a pickup clip.
- Pickup clips and earlier episodes go through the same voice, so the voice stays the same across the whole series.
- If HeyGen is unavailable, ElevenLabs Voice Changer, or Seed-VC / RVC (open source, GitHub) do the same job.

## 8. Edit and mix
Copy `scripts/build-lib.sh`, then write the episode's edit list from `references/edit-template.sh`: `seg` (a piece of a clip), `jseg` (picture from one clip, sound from another), `wseg` (picture over a prepared wav), `black` (cards), with `lab`, `title_card`, `end_card` and `bubble` overlays. Every piece is normalised to 720×1280, 30 fps, 48 kHz.
- Cold open → short black → title card → story → cliffhanger → end card with the next episode.
- Put a place/time label on the first 3 s of each new location. Phone messages are a drawn box with text.
- Cut every 2–5 s in dialogue. Break any shot longer than about 8 s with a reaction cutaway.
- `scripts/mix.sh`: dialogue ×1.6; score ×0.28 starting at the title card, ducked under the dialogue (sidechain), 3 s fade; final gain, then a limiter at −1 dB; about −15 LUFS. Check the printed peak stays below 0 dBFS.

## 9. Final check, then hand off
Before reporting the episode as done:
- a contact sheet of the whole cut at 1 frame every 2 s
- a full transcript
- full-size frames of the title card, labels and overlays
- the loudness and peak values
- the voice check for each speaking character (step 7b)

Export the episode and download it to `playlet/<series>/epN/`. Tell the user what happens in it, what you fixed and what small flaws remain. Update the series memory with new asset URLs, outfits and lessons.

## 10. Post (only when the user says so)
Posting is public. Post each episode only when the user asks for that episode.
1. `scripts/tiktok-copy.sh in.mp4 out.mp4 [kbps]` makes a 2-pass copy under 10 MB, the Claude in Chrome upload limit. About 530k fits 2:05 and 600k fits 1:45.
2. In Chrome, open TikTok Studio upload and send the file to the hidden file input.
3. Write the caption in the series language: 《series》第N集 · 标题, then a 1–2 line hook. Add hashtags: #短剧 #<series> plus 2–3 genre tags, #AI短剧 #shortdrama.
4. Turn on the **AI-generated content** label. Set it to post Now, visible to Everyone. Leave any automatic content-check settings prompt alone.
5. Confirm the post appears in the Posts list (it starts as "under review"), close the tab, and note earlier episodes' views so the user can compare.

## Don'ts
- Don't make media before the user has approved the series plan.
- Don't put two characters in one generated dialogue shot.
- Don't burn in subtitles or generate on-screen text unless the user asks.
- Don't hand over a clip you haven't looked at and transcribed.
- Don't count on an audio reference to keep a character's voice: Seedance follows its timing but speaks in its own voice. Re-voice every dialogue clip into the character's locked voice (step 7b) instead.
- Don't hand over an episode where a character's voice hasn't been through step 7b.
