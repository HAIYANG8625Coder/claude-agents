# Prompt shapes that worked (EP6)

Replace the bracketed parts. English prompt, Chinese dialogue in quotes.

## Character sheet (gpt-image-2, 16:9, 1k)
```
Character reference sheet, photorealistic cinematic still style, three panels side by side on a plain light-grey studio background: (1) head-and-shoulders bust, front view, (2) full body front view, (3) full body back view. Character: [name, age, origin, job]. [Build, hair, face], NO glasses. Wears [outfit, colours, no brand]. Soft even lighting, neutral expression. Same face, same outfit in all three panels. No text, no labels, no logos.
```
New outfit for an existing character: pass the original sheet as `image_urls[0]` and start with "Character reference sheet of the SAME woman as in the reference image (identical face, hairstyle and features)".

## Location plate (gpt-image-2, 9:16, 1k)
```
Photorealistic cinematic location plate, vertical 9:16, no people: [place, time of day, weather]. [3–5 concrete details]. [Light: cool/warm sources]. 35mm film look, shallow depth of field. No text, no logos, no readable signs.
```

## Keyframe (gpt-image-2, 9:16, refs: sheet + location)
```
Cinematic film still, vertical 9:16, medium close-up, single person only. The [woman/man] from the first reference image (same face, [hair], [outfit]) sits at [spot] of the [place] from the second reference image. [Props on the table]. [Pose, expression]. [She/He] looks slightly screen-[right/left] at someone off-camera. [Background in frame]. [Light]. Shallow depth of field, 35mm film look. Nobody else in frame. No text, no logos.
```
Keep the eyelines opposite for the two sides of a conversation, and the window or background on the matching side.

## Dialogue clip (Seedance, refs: keyframe + sheet)
```
Use <<<image_1>>> as the exact scene, framing and look; the [woman/man] is the same person as in <<<image_2>>>, same face, [outfit], NO glasses. Locked-off medium close-up, camera still. Only one person in frame; [she/he] talks to someone off-camera screen-[right/left]. [Voice: e.g. calm, measured standard Mandarin].
(0-4s) "[line 1]"
(4-6s) [listening beat: looks down at the cup]
(6-11s) [Softer:] "[line 2]"
Each line spoken only once. Sound: [2–4 short nouns]. Absolutely no burned-in subtitles, no captions, no text on screen. No background music.
```

## Multi-shot establishing clip (Seedance, refs: keyframe + sheet + location)
```
[Two/Three] shots in one clip, hard cuts between them. The [man] is the same person as in <<<image_2>>> ([outfit], NO glasses); the place is [place] in <<<image_3>>>.
Shot 1 (0-4s): matches <<<image_1>>>: [action], [framing], [camera move].
Shot 2 (4-8s): [framing], [action].
Shot 3 (8-12s): [close-up], [reaction].
No dialogue. Sound: [short nouns]. Absolutely no burned-in subtitles, no captions, no text on screen, no readable signs. No background music.
```

## Pickup clip for one line (Seedance standard, 7 s)
```
Use <<<image_1>>> as the exact scene, framing and look; … Locked-off medium close-up, camera still. …
(0-1s) She takes a breath.
(1-6s) In clear standard Mandarin, every syllable pronounced: "[line]" ([hard word split into syllables]).
(6-7s) She holds his gaze in silence.
Spoken only once. …
```

## Score (ElevenLabs music_v2, instrumental)
```
Cinematic underscore for [scene mood] in a short drama. [Lead instrument], [bed], [texture]; [emotion words]. Starts with a single low sustained note and a sharp hit at the very start, builds gently in the middle, a [swell] around [N] seconds, then ends on an unresolved suspended chord. Slow tempo around [N] BPM. No vocals, no drums, leaves space for dialogue.
```
