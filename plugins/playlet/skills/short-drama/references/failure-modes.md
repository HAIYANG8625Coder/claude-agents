# Failure modes and fixes

What goes wrong with AI video for short drama, how to prevent it, and how to fix it. Most of these are from Seedance 2.0. Check new models against this list on a test clip first.

| # | Failure | Prevent | Fix |
|---|---|---|---|
| 1 | "Copyright" refusal | No brands, logos, real posters/artworks, TV shows, sports matches or famous signage in prompts or reference images | Remove the item; use a frame grab instead of a reference image that contains it |
| 2 | Refusal or wrong lip sync when two characters share an action or a dialogue shot | One speaking character per clip; hand inserts for objects passed between people | Split into shot/reverse-shot clips |
| 3 | Line given to the wrong character | One visible speaker per clip | Regenerate that side only |
| 4 | Face drifts from the earlier episodes | Character sheet + keyframe as references in every clip | Regenerate with a frame from a good clip as `<<<image_1>>>` |
| 5 | Outfit or set changes when a reference is dropped | Keyframe per set-up; one outfit per character per episode | Regenerate with the keyframe |
| 6 | Glasses, jewellery or props appear or vanish | Say "NO glasses" etc. in the prompt; put the prop in the keyframe | Regenerate |
| 7 | Burned-in subtitles, often with typos | "Absolutely no burned-in subtitles, no captions, no text on screen" | Regenerate; never try to cover them |
| 8 | Ambience description read out as narration (often in English) | Ambience as 2–4 short nouns | Mute that stretch |
| 9 | Line repeated | "Each line spoken only once" | Mute or cut the repeat |
| 10 | Word garbled or a syllable dropped (前未婚夫 → 前未夫) | Short, clear lines; split hard words into syllables in the prompt | 5–7 s pickup clip of that line |
| 11 | Stumble or extra syllable | Fewer lines per clip | Cut the audio, cover with the listener's shot (J-cut) |
| 12 | Dissolve or double exposure where a multi-shot clip changes shot | Hard cuts asked for explicitly | Trim around it (check at 5 fps) |
| 13 | Colour or face artifact near the end of a clip | Ask for only the length you need | Trim and fade |
| 14 | Line too quiet under music | Clear delivery asked for in the prompt | Raise that segment; duck the music with sidechain |
| 15 | On-screen text (phone, report) wrong or unreadable | Don't generate readable text | Add it in the edit with drawbox + drawtext |
| 16 | Voice changes between clips of the same character | No reliable prevention at generation: an audio reference only fixes timing | Speech-to-speech every clip into the character's locked voice (SKILL step 7b); check with `voice-check.py` |
| 21 | Background sound jumps at every cut | One room-tone bed per location | Re-voiced clips go over the same bed (`voice-lock.sh`) |
| 22 | Mix clips after a positive final gain | Gain before the limiter (`mix.sh`) | Re-run mix with a lower gain; peak must stay below 0 dBFS |
| 17 | Over-acted expressions (wide eyes, open mouth) | "restrained", "small movements", "composed" in the prompt | Use the calmer part of the clip, or regenerate |
| 18 | Whisper says a line is wrong when it isn't | Use medium on the stretch; initial_prompt "以下是普通话。" | Trust medium plus your own check of the picture |
| 19 | Whisper invents text on silence ("请点赞订阅") | vad_filter | Ignore it once the picture confirms there's no speech |
| 20 | Upload fails in Chrome | Keep the file under 10 MB | `tiktok-copy.sh` with a lower bitrate |
