---
name: news-brief
description: Make a 9:16 tech news or tech analysis video (科技快讯 / 新闻解读) in Michael's cloned voice, in the style of Xiaohongshu tech-news accounts like 拜托了谭同学. One fixed frame (brand tag, a 3-line headline with a blue news line, a faded watermark), one browser-style window where real source screenshots with the key sentence in yellow marker scroll in on every sentence, and a quote-mark subtitle band. 25–40 s for a news brief, 60–90 s for an analysis with an ironic hook and a human story. Use when Michael asks for a news video, 科技新闻 / AI 快讯 / 新闻解读 / 资讯视频, "explain this news (or article, tweet, launch) in a short video", "like 谭同学", or gives a news link and wants a video, even if he doesn't name this skill.
---

# News brief (style preset L: tech news window)

What this makes: a vertical video where the headline stays fixed and the evidence changes inside one window, sentence by sentence, while Michael's cloned voice reads a news script. Why it works and what the format is: `avatar-video/brand/TECH-NEWS-PLAYBOOK.md` (read it first). Worked example: `avatar-video/brand/news-brief/example/` (`brief.json` + `shots.json`).

Scripts: this skill's `scripts/` (`$N` = `.claude/skills/news-brief/scripts`), plus voice-video's take, sync, mix and QA scripts (`$S` = `.claude/skills/voice-video/scripts`). Run from the repo root with `export PATH="$HOME/.local/node/bin:$PATH"`. Setup checks (voice id, node_modules, HeyGen sign-in): voice-video SKILL.md step 0.

## 1. Facts first
1. **AI topic: read the AI wiki first** and follow `avatar-video/brand/AI-WIKI.md` (background only; the news itself needs its own source).
2. Read the source Michael gave, then find the **primary source**: the official post, the filing, the paper, the repo. Note 3–6 facts with their URL and the exact sentence that proves each one.
3. Decide the kind: **brief** (one launch or event, 25–40 s, 5–8 sentences) or **analysis** (a story with a point, 60–90 s, 12–18 sentences). Use the playbook's structure for that kind.
4. If a fact is only reported, the script says "据报道". Don't write what you can't point to on screen.

## 2. Script and headline (Michael approves before anything is built)
- Headline: two white lines `topic：` + hook, one blue line with the news (≤ 12 characters a line). Same words for the note title, shortened.
- One script sentence per shot. Each clause (between commas) ≤ 14 characters, so the subtitle fits between the quote marks.
- Write for the ear (numbers as words, see voice-video step 1): 二零二二年, 七亿多条. English names stay in English.
- Starts on the hook, ends on the meaning or a contrast. An opinion goes in only if Michael gave it: never invent one in his voice. No greeting, no "点赞关注". The question for comments goes in the note text.
- Show Michael a table: sentence → what's in the window → source URL. **Wait for his OK.**

## 3. Evidence: shots.json → real screenshots
For each sentence pick the picture (playbook order: primary source with a highlight, community voice, real footage, product UI). Then write `<folder>/shots.json` and capture:
```bash
V=avatar-video/videos/<YYYY-MM-DD>-<slug>
node $N/shoot.mjs $V            # or: node $N/shoot.mjs $V 03-hn   (one shot again)
```
- `from`: where the crop starts (a selector such as `h1` or `#Section_id`, or `text:<words on the page>`). `highlight`: the exact sentence to mark in yellow. The crop ends 160 px under the lowest highlight, so the scroll stops on it.
- Default `width` 480 (phone layout, readable text). Use 560–760 with `zoom` 1.15–1.3 for desktop-only pages or collapsed mobile sections.
- It warns when a highlight or `from` isn't found: copy the words exactly from the page.
- A site that shows a bot check (Cloudflare "Just a moment", "Verify you are human"; openai.com did on 2026-12-22) prints `BLOCKED <host>` and writes no PNG. Never screenshot the check page: keep the original as the source and show its exact words in a `quote` card (labelled 原文摘录), or use another public page with the same facts.
- **Read every PNG yourself**: is it the right part, is the marker on the right words, are there no logins, popups or private names? Fix and capture again.
- Footage that isn't a page (product video, B-roll): put an `.mp4` in `assets/` (Michael's own, the company's press kit, or a free catalog clip from the `media-use` skill; paid generation only after asking). A screen recording of a live page: voice-video's `record_page.mjs`.
- A fact with no good picture gets a `card` (big number + line) instead.

## 4. brief.json → preview without voice
Write `<folder>/brief.json` (fields are documented at the top of `$N/news_brief.py`; copy the example): `head`, `head_accent`, and one scene per sentence with `say`, `media`, `quote`, `card` or `bars`, and `src` ("来源：TorrentFreak"; required on every screenshot). Then:
```bash
python3 -I $N/news_brief.py $V --placeholder
python3 -I $S/sync.py $V --dir .voice-fake --karaoke --cut
cd $V && npx hyperframes check && npx hyperframes snapshot --at <0.5, and the middle and end of every scene>; cd -
```
Read the contact sheet. Check that:
- frame 0 reads as a cover (headline clear, the first shot meaningful);
- every marked sentence is on screen by the end of its scene;
- no caption touches the quote marks (if one does, split the clause);
- no shot shows a blank area or a wrong crop.
Render the preview (`npx hyperframes render`, rename it `renders/<slug>-preview-no-voice.mp4`) and send it with the script table. **Wait for Michael's OK** (script and cards before the voice, always).

**English version (TikTok):** `"lang": "en"` and `"layout": "tiktok"` in `brief.json`; write numbers as `{fifteen thousand|15,000}` (voice | caption), and run `sync.py` with `--karaoke --words --cut`. Captions there are whole clauses on two lines, and photos or illustrations go outside `assets/shots/`. Take the voice with `language: en`. Details: the header of `news_brief.py`; rules that worked: `agents/ai-tech-news/memory/tiktok-writer.md`.

## 5. Voice, build, render
```bash
zsh $S/heygen_take.sh $V                              # one take of the whole script (free model; say so first)
python3 -I $S/slow_take.py $V 0.92
python3 -I $S/build_vo.py $V --dir .voice-heygen-full-0.92
python3 -I $N/news_brief.py $V                        # real length, real scroll times
python3 -I $S/sync.py $V --karaoke --cut
cd $V && npx hyperframes check && npx hyperframes render; cd -
python3 -I $S/qa.py $V
```
Music is optional and quiet. If wanted, fetch a calm catalog track as `assets/bgm-src.wav` (see the docstring of `$S/product_intro_mix.py`), run `python3 -I $S/product_intro_mix.py $V --vol 0.08`, then `news_brief.py` and `sync.py` again so the video plays `assets/mix.wav`. Per-scene `"sfx"` in brief.json works the same as in intro.json.

Check `renders/qa.png`: length, peak ≤ −1 dB, no long silences, captions match the words, and the end signature shows. Send the MP4 (SendUserFile) and say what to listen for (names, numbers). Log it in `avatar-video/videos.md` (`· 9:16 ·`, preset L, length, render path).

## 6. Hand over
After Michael's yes: the `xhs-post` skill for a Xiaohongshu video note (in Chinese; the script as the note text in short paragraphs, the sources named, a line that the voice is an AI clone, 笔记含AI合成内容, topics like #科技资讯 #人工智能 plus the company's tag), or `x-post` / `youtube-post`. Never post without his OK. Then offer to add new sources to the AI wiki.

## Rules
- Our brand, not theirs: `Michael · AI 快讯`, window `MICHAEL.AI` or the series name. Never copy another creator's name, watermark or window label.
- Real screenshots only, unedited. A `quote` card is copied word for word from the page and never made to look like a screenshot. The marker goes only on words that are on the page. Every screenshot has a source chip.
- Public pages, a clean headless browser, no logins. Cover or skip anything private.
- If Michael corrects the format, add the lesson to the playbook's last section.
