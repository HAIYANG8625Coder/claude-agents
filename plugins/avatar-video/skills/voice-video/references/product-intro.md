# Product intro (style preset J, 小西设计所 style)

A 9:16 video that introduces one product (an app, an AI tool, a gadget, a new feature) the way the Xiaohongshu tech creator 小西设计所 does: start from an everyday annoyance, admit what you expected, then show what the product really does, how it works, a step-by-step demo, how popular it is, what went wrong, your own take, and a question. Michael's cloned voice over bright cards, no face.

Worked example: `avatar-video/brand/product-intro/muse/` (the Meta Muse video, 2026-11-29, 1:48, approved and scheduled on Xiaohongshu). Use it whenever Michael asks for "a product intro", "introduce <product> like the Muse video", "小西的风格", or a 产品介绍 / 测评风格 video.

## What we learned from 小西设计所 (read 2026-11-29, about 15 notes)
- **Titles:** a question hook ("火遍全球的UI UX Pro Max你用上了吗？", "手机背面加块屏，能玩出多少花样？") or a line with a twist ("十代，确实先于时代，但后来时代拐了个弯"). Keyword first.
- **Cover:** the subject in the middle, glossy product icons floating around it, two lines of big text at the bottom: the product name, then one benefit.
- **Captions (the note text):** short. Open on a pain point ("告别AI大红大紫塑料风！") or a personal scene. The turn "本来以为…用下来才发现…" (Michael uses "研究了一下才发现" when he hasn't used the product). Chatty: 哈哈, ～, 还挺能干, 嘿，平时还真用得上. One idea per line, few specs. End with a question to viewers (你觉得怎么样呢？).
- Most of her notes are videos; the caption stays short and the video carries the content.

## Script pattern (the scripter gets this; 80–110 s at pace 0.92)
1. **Hook = the viewer's annoyance** as a question (你有没有，忘了退订、每月悄悄扣钱的会员？).
2. **Name the product** in one short line.
3. **本来以为…才发现…**: what people assume it is, then what it really does. Attribute the company's claims (Meta 说).
4. **Explain the one term** a beginner needs (这种能自己办事的 AI，叫 Agent).
5. **What came before** and why it stayed niche (one line, sourced).
6. **Why it's easy now** (where it lives, price).
7. **How it works: three layers or parts**, each a line, each claim attributed.
8. **A step-by-step demo of the most typical use**, spoken as 流程示意，非实测 when Michael hasn't used it. Anything the sources don't document is conditional (如果算敏感操作…).
9. **Popularity**: one dated, sourced number (chart rank, downloads) and the local angle (Singapore launch).
10. **What went wrong**: reported problems, said as 据报道 / 路透报道, plus the company's reply.
11. **我觉得**: one practical tip.
12. **Closing question** the viewer can answer.

Rules: no first-hand claims Michael didn't make; every number in RESEARCH.md with its source; keep English "Agent", "token", "skill". Run the reviewer: it caught an over-claimed approval card and an unsourced "reads pass through" in the Muse demo.

## Scenes (one scene per idea; several spoken lines can share one)
| Beat | Card in the kit (classes in `scripts/product_intro_template.html`) |
|---|---|
| Hook | `.big` + `.mid.grad` question (class `pop0`, so it is on frame 0 = the cover), then `.card.bill` rows with a red 扣款 chip |
| Product | `.ico` glossy tile (an emoji or a letter, never the real logo) + `.big` name + `.chip.dark` date |
| 本来以为 | `.bubble` with an `.x` stamped on it, then `.mid` / `.big.grad` / `.chip.dark` "Meta 说" |
| Term | huge `.big.grad` word + `.mid` definition |
| Before | `.term` terminal window (label it 示意) + chips |
| Easy now | `.card.chat` with `.msg` bubbles (示意) + `.chip.green` |
| Architecture | `.arch` with three `.card.ly` layers joined by `.dn` arrows; `.mini` chips inside; the key layer gets `.hot`; `.tag` for "Meta 说" / "据报道"; a `.pbar` that fills |
| Demo | `.seq`: `.ban` banner 「流程示意 · 非实测」, four `.lh` lane heads, `.ll` lifelines, arrows as `{{arrow id from to y "label" [hot] [dash]}}`, a `.qb` question badge, a `.log` bar |
| Popularity | `.card.rank` with a `.n.grad` number and chips |
| Problems | `.card.news` (paraphrased, "转述，非原文", no outlet logos) + a `.stamp` with the company's reply |
| Opinion | `.chip.dark` 我觉得 + `.card.ck` checklist |
| Question | two `.big` lines + `.chip.dark` 评论区聊聊; the signature appears by itself for the last 2.6 s |

Every scene but the hook and the question carries a `.src` source line. Each scene gets its own pastel background automatically (set `"bg"` in intro.json to pick one).

## Build it
1. Copy `avatar-video/brand/product-intro/muse/` into the new video folder and rewrite the three files:
   - `intro.json`: the pill text at the top and the scenes, each with its spoken lines (the approved script, split into scenes);
   - `scenes.html`: one `<div class="scene" id="scN">` per scene, in order;
   - `beats.js`: when each element appears, timed on spoken words: `pop("#id", W("phrase"))`, `show`, `stamp`, `fill`, `sq("#q1", "phrase")` for a sequence arrow. W takes the first time the phrase is said; `W("phrase", 2)` for the second.
2. Preview the cards before any voice, with a placeholder take (0.2 s per Chinese character):
   ```bash
   python3 -I $S/product_intro.py <folder> --placeholder
   python3 -I $S/sync.py <folder> --dir .voice-fake --karaoke --push --cut
   ```
   Snapshot the end of every scene (`npx hyperframes snapshot --at <each scene end from timing.json>`), fix overlaps, and send the contact sheets to Michael. **His OK on the cards comes before the voice.** The missing `assets/vo.wav` error in `check` is expected at this point.
3. After his OK, record one take and build the voice-over (SKILL.md steps 2–3), then rebuild and sync on the real take:
   ```bash
   python3 -I $S/product_intro.py <folder>
   python3 -I $S/sync.py <folder> --karaoke --push --cut
   ```
4. Music and sound effects, mixed by a script:
   - **Music:** the default is HeyGen catalog track `fd9688e1` ("light discreet upbeat background music, warm tech-creative mood", 82 s, looped), used on Muse. Its download link expires, so fetch it fresh: HeyGen MCP `search_audio_sounds` with that description, pick the result whose id starts `fd9688e1`, and save it as `assets/bgm-src.wav` (`curl -o`). A different track is fine if Michael asks; keep it light and without vocals.
   - **Sound effects:** set `"sfx"` on a scene in `intro.json` to play one at its start (Muse: whoosh on the architecture and the demo, whoosh-short on the chart, glitch-1 on the problems, sparkle on the opinion, ping on the question; the hook always gets a pop). With no `"sfx"` anywhere, the script places pop, a few whooshes, sparkle and ping by itself.
   ```bash
   python3 -I $S/product_intro_mix.py <folder>      # voice + music at 0.11 (--vol) + effects → assets/mix.wav
   python3 -I $S/product_intro.py <folder>          # the page now plays mix.wav
   python3 -I $S/sync.py <folder> --karaoke --push --cut
   ```
   Then `check`, render, `qa.py`. On Muse the script's mix matched the hand-made one sample for sample.

## Pitfalls seen (Muse, 2026-11-29)
- HeyGen squeezed the word times of "叫 Sentinel … Meta 说" into 0.3 s, so a caption showed a second early. Check odd gaps in `words.aligned.json` against the audio loudness (50 ms RMS frames) and fix the times by hand; keep a copy as `words.aligned.fixed.json`, because `build_vo.py` rewrites the file.
- Don't keep a template `.html` with `data-composition-id` in the video folder: `check` counts it as a second root composition. Builder files stay in the skill.
- White text inside a pale icon tile fails the contrast check even when it's an emoji: `.ico.green` and `.ico.amber` use ink.
- The placeholder take guessed 114 s; the real read was 108 s.
