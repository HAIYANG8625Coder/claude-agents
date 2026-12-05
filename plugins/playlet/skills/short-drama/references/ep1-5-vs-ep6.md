# What EP6 changed, compared with EP1–EP5

《凌晨三点的K线》 EP1–EP5 were made the simple way: 8 clips × 15 s, each clip one long take straight from a prompt with the character sheets as references, stitched in story order with a title card at the end. EP6 was rebuilt after studying other short-drama pipelines (GitHub Claude skills such as OnlyShot, drama-director-skill, ai-film-skills; Chinese Seedance guides on 知乎 / SegmentFault; TikTok retention advice).

| | EP1–EP5 | EP6 | Why |
|---|---|---|---|
| Opening | Story starts at the beginning; title at the end | **Cold open**: the two sharpest lines (≈4 s), then the title card | Viewers decide in the first 3 seconds. Open on conflict, not on scene-setting |
| Shot length | One 15 s take per clip, few cuts | **2–5 s cuts**; clips are raw material, re-ordered in the edit | Long takes feel slow on a phone; guides suggest one action per 2–6 s shot |
| Two-person scenes | Both characters in one clip; Seedance refused several ("copyright"), and lines sometimes went to the wrong person | **One character per clip**, cut as shot/reverse-shot, with J-cuts (one person's line over the other's reaction) | No refusals, every line lip-synced to the right face, and real coverage to edit with |
| Visual control | Character sheets + location plates only; props and outfits drifted (envelope became a folder, missing phone-screen shot, actor in the wrong place) | **Keyframe per clip** drawn first with gpt-image-2 (sheet + location as refs), used as `<<<image_1>>>` | Composition, costume, props and eyelines are fixed before animation |
| Character sheets | Single-view sheets | **3-panel sheets** (bust, full front, full back), new sheet for each new outfit | Holds the face and the whole outfit from every angle |
| Model | Seedance 2.0 Fast 720p for everything | Fast for most clips, **standard Seedance 2.0** for the cold-open clips | Sharper face and motion where the viewer decides to stay |
| Clip length | Always 15 s | 7–15 s, only what the clip needs | Cheaper, less filler to trim |
| Fixes | Regenerate the whole 15 s clip, or mute a stretch | **Pickup clip** of one line (7 s); stumbles cut and covered by the listener's shot; dissolves trimmed | Fix the one bad second, not the whole clip |
| Review | Contact sheet + whisper per clip | Same, plus **word timestamps** for cut points, whisper **medium** on doubtful words, 5-fps checks at multi-shot cuts, full-size checks of title and overlays | Caught "前未夫" and a one-frame dissolve that the 1-fps sheet missed |
| On-screen text | Asked Seedance for phone screens (garbled or missing) | Message bubble added in the edit (drawbox + drawtext) | Readable, correct Chinese every time |
| Ending | Cut to black, title card | **Ending hook** (Arif sees them and walks into the rain) + end card naming the next episode | Gives a reason to watch the next one |
| Length | 2:00–2:05 | 1:45 | Retention drops after ~90 s; tighter is better |

## Tested and did not work
- **Fixed voice by audio reference.** A minimax TTS recording of Xiaoyu's monologue was passed as `audio_urls`. Seedance matched its timing and pauses but generated its own voice (envelope correlation with the reference ≈0.3). An audio reference is a timing cue, not a voice lock.

## Still open
- A consistent voice per character across clips. Options: dub all lines with one TTS voice per character and accept looser lip sync, or a model with real voice ids.
- Subtitles as an A/B test (most short-drama viewers watch muted).
- Comparing EP6's views with EP4–EP5 to see whether the hook and pacing changes helped.
