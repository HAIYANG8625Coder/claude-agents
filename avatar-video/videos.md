# Avatar videos

Every video made with `/avatar-video`. The scripter reads this to avoid repeats; the last line of each entry says what to improve next time.

## 2026-12-27 · 不会写代码，也能做个分账小工具 · bun style (preset N) · 16:9 · APPROVED 28 Dec, not posted
- Folder videos/2026-12-27-claude-code-demo-v2, 2:17, one HeyGen take at pace 0.92; silent version in v1-silent/. Demo source: series/claude-code-demo-split-bill.
- Vertical 9:16 version from the same voice: videos/2026-12-28-claude-code-demo-vertical (made with template-bun), waiting for his review.
- Next time: start from template-bun; the first 35 s had fixed times and had to be retimed by hand.

## 2026-12-27 · AI 帮你解决一件事 1-3 (租房合同, 简历, 自动扣费) · 16:9 + 9:16 · all scheduled 28-30 Dec, YouTube + Xiaohongshu
- Source: series/everyday-ai (README has the state). Folders videos/2026-12-26-everyday-<1|2|3>-<full|short>.
- Rendered with voice, waiting for his listen: 2 full (2:17), 3 full (1:57), shorts 1, 2, 3 (1:04-1:09). Voice cost 13 HeyGen credits.
- 1 full (2:56): 19 cards with his real Claude app recording, cards approved 2026-12-27, voiced and rendered, waiting for his listen.
- Next time: record only the chat area; a full-screen take shows the sidebar, name and folder names, and had to be cropped.

## 2026-12-26 · 搬家日 vlog · 9:16 · v2 with voice, waiting for review
- Folder videos/2026-12-26-moving-day (build.py → index.html): 5 photos, 10 camera moves, Chinese captions, 30 s, no voice. Music: ukulele loop (80 bpm), every cut on the 0.75 s beat.
- Private details in the photos (address, plate, phone number, bystanders' faces) blurred before the edit. Render: renders/moving-day-v1.mp4.
- v2 (2026-12-26): script approved, voiced in one HeyGen take at pace 0.92, 0.7 s pause added after 车来了, scenes and captions re-timed to the words, music ducked. 31.6 s, peak -3.5 dB. Render: renders/moving-day-v2.mp4; v1 source in v1-no-voice/. Waiting for his listen.

## 2026-12-11 · 看懂AI 第1集：大模型 (one video per concept) · 9:16 · silent preview, waiting for review
- Michael wants one short video per concept, deeper than the 10-in-1 short. Scripts for all 10: videos/2026-12-11-ai-top10/SERIES-SCRIPTS.md (7 scenes each: hook, everyday picture, how it works, real example, misunderstanding, summary, next episode).
- Ep 1 sample: videos/2026-12-11-ai-ep01-llm, flash-card look (blue), 88 s with placeholder timing, renders/ep01-llm-preview-no-voice(-small).mp4.
- Ep 1 extended (Michael asked): 4 scenes on how the same model reads pictures, sound and video (Gemini docs: small image 258 tokens, audio 32 tokens/s, video 1 fps by default), 11 scenes.
- Ep 1 v1 voiced (2026-12-11): one HeyGen take, slowed to 0.92, 112.2 s, peak -1.0 dB, no gaps; renders/ep01-llm-v1.mp4 (+ -small). Waiting for Michael's review. Frame 0 shows the hook headline.

## 2026-12-11 · 10个AI热词，一次讲清 · 9:16 · silent preview, waiting for review
- Folder: videos/2026-12-11-ai-top10 (gen_scenes.py → scenes.html, beats.js, theme.css). New flash-card look, one colour per concept; Michael asked to drop the earlier styles and make one short intro of the top 10 concepts.
- Concepts: 大模型, token, 训练, 提示词, 幻觉, RAG, Agent, 多模态, 扩散模型, 具身智能. Music: ukulele loop (track A).
- Preview 2:09 with placeholder timing; renders/ai-top10-preview-no-voice(-small).mp4. Next: Michael approves the script, then the voice.

## 2026-11-11 — 新加坡小一｜外国人报名5步 (approved by Michael, not posted yet)
Platform: xhs · Length: 52.8 s · Folder: videos/2026-11-11-sg-p1 · Source: Michael's own note of the same name
Voice: macOS Tingting (no avatar yet, HeyGen not signed in) · Script: reviewer's fixed Script 2 (mistake-first hook, +86 → +65)
What to improve next time: listen for how Tingting reads "M O E / I O I / P D F"; add soft music once signed in to HeyGen.

### 2026-11-12 — re-voiced in Michael's cloned voice (v2, waiting for his review)
Voice: HeyGen instant clone `michael-voice-clone-2min` (made by Michael in the HeyGen web app from voice-samples/michael-voice-clone-2min.mp3), model heygen-voice-1-turbo-free (free). Generated per sentence via the HeyGen MCP in the Claude Code CLI (the desktop app's HeyGen sign-in fails with "Invalid redirect URI"). Joined with tools/heygen-voice.py; scene/caption times remapped from the Tingting timing. Length 48.4 s. Render: renders/2026-11-11-sg-p1_2026-11-12_09-49-09.mp4. Tingting v1 kept in tingting-v1/.

### 2026-11-12 — v3: one-take voice (waiting for Michael's review)
Michael's v2 feedback: "lagging during this video and end of this video, sounds incoherent". Cause: voicing one sentence per call resets the intonation each time and leaves uneven holes (extra 0.4–0.6 s pauses inside 第三步 and 完整清单 plus the added gaps, so the ending stumbled).
Fix: the whole script in ONE HeyGen create_speech call (same clone, free model), sentence times from HeyGen's per-word timestamps (tools/heygen-whole.py), scenes moved with tools/retime.py, captions timed from the word timestamps, scene fades end exactly when the next scene starts. Length 45.6 s. Render: renders/2026-11-11-sg-p1_2026-11-12_21-14-18.mp4. v2 kept in heygen-v2/.
Lesson: always voice the whole script in one take; never stitch sentence-by-sentence TTS.

### 2026-11-12 — v4: same take, 8% slower (APPROVED by Michael: "not bad")
Michael asked to slow down a little. HeyGen ignores `speed` for instant clones (it returned the same 45.2 s take), so the v3 take was stretched to 92% tempo with ffmpeg atempo, pitch kept (tools/slow-take.py), then heygen-whole.py --dir .voice-heygen-full-0.92, retime.py, captions from the scaled word times. Length 49.5 s. Render: renders/2026-11-11-sg-p1_2026-11-12_21-26-14.mp4. v3 kept in heygen-v3/.

### 2026-11-12 — v4.1: captions on the sound (approved v4 + timing fix)
Same voice as v4 (0.92). Captions and scene changes now snap to where the voice actually restarts after a pause (HeyGen's word starts run ~0.15–0.2 s early), via the new voice-video skill (build_vo.py + sync.py). Length 49.5 s. Render: renders/2026-11-11-sg-p1_2026-11-12_21-48-09.mp4. v4 kept in heygen-v4/. Michael asked for this update; waiting for his listen.

## 2026-11-12 — 我怎么做这条视频（克隆声音，免费版）
Platform: xhs · Length: 45.4 s · Folder: videos/2026-11-12-how-i-make · Made with the voice-video skill (one take, 0.92)
Script: Script 1 (reviewer-fixed) with Michael's change: step 1 = "在安静的房间，录两分钟自己的声音" (not the old-video route, since most viewers don't have one).
Render: renders/2026-11-12-how-i-make_2026-11-12_22-12-27.mp4 — waiting for Michael's review.
What to improve next time: the take script used to strip all spaces, so HeyGen read "ClaudeCode"; fixed (only spaced single letters are joined). Matching is now letter by letter.

### 2026-11-12 — 我怎么做这条视频 v2: made more attractive after studying 数字人小米 on Xiaohongshu
Their top tutorial (不会剪辑也能出片, 675 likes / 1571 saves / 169 comments) uses a HUD "studio" frame, a LIVE face picture-in-picture, flow diagrams, real proof visuals, keyword-highlighted captions and a save / comment-keyword call to action. Applied (same voice, same script): HUD frame + timecode + progress bar, a LIVE voice meter that moves with the speech (our face stand-in), karaoke captions, slow zoom per scene, a flow diagram (整篇稿子 → 一次录完 → 慢 8%), the real stitched-vs-one-take waveforms on the 坑 / fix scenes, a "先收藏 · 下次照着做" chip, a quiet music bed and 7 sound effects. v1 kept in v1/. Render: renders/2026-11-12-how-i-make_2026-11-12_22-22-57.mp4 — APPROVED by Michael.

### 2026-11-12 — 我怎么做这条视频 v3: humanized script (APPROVED by Michael, replaces v2)
Ran the humanizer skill over the voice-over: cut the slogan closer "剩下的交给 Claude Code" (now "剩下的步骤，Claude Code 帮我跑完"), merged the fragment row "一句一张卡片，字幕对准每个字" into one sentence, and replaced the repeated "所以只能手动" with a true first-person detail ("我试过走接口克隆，免费版直接拒绝" / "桌面版我一直登不上"). Same facts and 13 scenes; new take, 0.92 pace, re-synced and remixed. Length 46.5 s. Render: renders/2026-11-12-how-i-make_2026-11-12_22-50-38.mp4. v2 kept in v2/.

### 2026-11-12 — 我怎么做这条视频 v4: on-screen links (waiting for Michael's review)
Same voice and script as v3. Added app.heygen.com/avatar/voices under the step 2 card, "skill: voice-video · 已开源" on the Claude Code card, and github.com/HAIYANG8625Coder/claude-agents on the end card. Length 46.5 s. Render: renders/2026-11-12-how-i-make_2026-11-12_22-58-27.mp4. v3 kept in v3/. Note: Xiaohongshu may limit reach for notes that show outside links; there is a v3 without them.

### 2026-11-12 — 我怎么做这条视频 v5: "just give a topic" (waiting for Michael's review)
Michael's change: the viewer doesn't record or write anything per video; they give Claude Code a topic, it writes 2 scripts, they pick one, and it voices it in one take and makes the cards and captions. Lines 7, 8, 11, 12 rewritten (humanizer rules), scenes 6, 7, 10, 11 redrawn (题目 → Claude Code; 写 2 版稿子 → 我挑 1 版 → 一次录完; 卡片 + 字幕; 不用录 · 不用剪 · 10 分钟一条). Links kept. Length 47.3 s. Render: renders/2026-11-12-how-i-make_2026-11-12_23-03-41.mp4. v4 kept in v4/.

### 2026-11-12 — 我怎么做这条视频 v6: no recording per video, coherent story (FINAL, approved by Michael; published on Xiaohongshu 2026-11-12)
Michael's change: drop the stitched-voice mistake; make clear nothing is recorded or edited per video (Claude Code does script, voice-over and visuals); whole video logically coherent; review before changing. video-reviewer verdict FIX: added "what this is" (open-source skill on GitHub), removed the line 2 / line 7 repetition, dropped jargon (接口) and the invented quiet-room advice, "一条我只花十分钟" (his time). Story: hook → only a topic → open-source skill → one-time setup (3 steps, only recording is the 2-min sample) → every video: topic → 2 scripts, pick 1 → cloned-voice voice-over + cards + captions → 不用录 不用剪 10 分钟 → question. 12 scenes, 44.3 s. Render: renders/2026-11-12-how-i-make_2026-11-12_23-13-11.mp4. v5 kept in v5/.

### 2026-11-12 how-i-make-en v1 (English version for X; APPROVED, posted on X 2026-11-12)
- English translation of how-i-make v6: same 12 scenes, music and sound cues; new one-take English voice (HeyGen, language en), pace 0.92, karaoke + push.
- heygen_take.sh now takes VOICE_LANG (default zh); acronym joining only touches capital letters, so "there's a" is no longer merged.
- Length 46.6 s. Render: `avatar-video/videos/2026-11-12-how-i-make-en/renders/2026-11-12-how-i-make-en_2026-11-12_23-45-54.mp4`

## 2026-11-13 — Jensen Huang is out: what NVDA's price really says
Platform: x · Length: 43.3 s · Folder: videos/2026-11-13-nvda-huang (no-avatar mode: cloned voice, one take, pace 0.92, karaoke + push, music bed)
Script: Nvidia is down 31 percent from its high. Most of that happened before the scandal. On November sixth, the New York Times reported on a U.S. intelligence memo. It linked CEO Jensen Huang to an alleged Chinese intelligence asset. Six days later, Huang resigned. That's a governance and national-security risk, not gossip. From November sixth to the twelfth, Nvidia fell 11 percent. AMD rose 31 percent. Money moved inside AI chips. It didn't leave AI. General thinking only. Separate three shocks: the sector crash, the scandal, and the fundamentals. Then watch what's next: earnings on November seventeenth, and a permanent CEO. Not financial advice. How do you handle headline risk?
Render: renders/2026-11-13-nvda-huang_2026-11-13_00-30-45.mp4 (v2: removed the "Michael's cloned voice" box at Michael's request; v1 kept in v1/). APPROVED, posted on X 2026-11-13 with video.
What to improve next time: check the market is closed before calling a price a "close" (Nov 12 was still trading, so the figures are labeled midday); the reviewer caught "nearly half" vs the real ~71% before the scandal.

### 2026-11-13 — NVDA re-styled: preset A "Market news" (waiting for Michael's review)
Michael's feedback on his two X videos: they look the same; make them better and give them different styles, keeping his cloned voice. Same take, script, timing and music mix as the approved v2 (no new HeyGen call); only the visuals changed. New look: light paper background, ink type, red/green numbers, serif "Market Notes" masthead, black ticker tape, full-width −31% hook + price line, a paraphrased news clipping with an "ALLEGED" stamp, a "HUANG RESIGNS" slab, big bars growing on the spoken words, calendar tiles, hard cuts (new `sync.py --cut`). Folder: videos/2026-11-13-nvda-huang-market · Length 43.3 s · Render: renders/2026-11-13-nvda-huang-market_2026-11-13_09-10-43.mp4. The original dark version is untouched in videos/2026-11-13-nvda-huang/.
Also added: style presets A–D in brand/DESIGN.md; avatar-video and voice-video now pick a preset per video instead of copying the last one.
What to improve next time: try preset C (bold type) or B (real screen recordings) for the next X video, so three videos in a row don't share a look.

## 2026-11-13 — 视频风格教程（4种风格）· preset C bold type (published on Xiaohongshu 2026-11-13)
Platform: xhs · Length: 47.9 s · Folder: videos/2026-11-13-video-styles · Style: C · bold type (full-screen color per scene, huge words, hard cuts via `sync.py --cut`, karaoke captions in a black pill)
Follow-up to 我怎么做这条视频. Michael picked Script 2 only (the tutorial) and asked for a humanizer pass: cut the slogan closer, added true details (the 2 X posts looked alike; the skill literally said "keep its styles and layout"; this video is style C). One HeyGen take, zh, pace 0.92.
Demo inside: the English NVDA market-news render (muted, scene 5) and the dark vs market versions side by side (scene 7, both from media 21.0 s so the bars grow together); stills of the two X videos in the hook; the real SKILL.md line in a code card.
Render: renders/2026-11-13-video-styles_2026-11-13_09-30-45.mp4. Note: x-assistant/xhs-video-styles-post.md.
What to improve next time: a full-frame scene that shows at frame 0 needs `opacity:0` in CSS (sync's set at 0 shows it) or lint errors with gsap_fullscreen_overlay_starts_visible.

## 2026-11-13 — 微软宕机20多小时，到底怎么回事儿？ (published on Xiaohongshu 2026-11-13)
Platform: xhs · Length: 59.8 s · Folder: videos/2026-11-13-msft-outage · Style: A · news desk ("科技快讯" masthead, status ticker) with 小Lin说-style evidence cards (paraphrased headline collage, highlighter marks, 说法更新 before/after cards, 未证实 stamp)
Michael first approved a 38 s practical script (Script 2, kept in v1-script2/), then asked to learn from 小Lin说 on Xiaohongshu; her patterns are now in brand/NEWS-PLAYBOOK.md and video-scripter reads it for news topics. He picked the 60 s Version B. One HeyGen take, zh, pace 0.92.
Script: 微软宕机二十多个小时，到底怎么回事儿？美东周四下午开始，Outlook、Teams、Copilot 都受了影响。但原因，微软的说法更新了。微软一开始说负载太高。后来补充，不是流量变多，而是一批服务器突然不可用。说白了，就像超市收银台突然关了几个，人全挤到剩下的。只是个比方。至于为什么，有报道称可能和配置更改有关，微软没证实。有公司推迟了财报，英国 NHS 部分服务也受影响。现在正在恢复，部分用户可能还有问题。我觉得，邮件、聊天、文件、AI 绑在一家，出事就全停。所以宕机期间发的邮件，先别急着重发。微软说重试延长到四十八小时，邮件可能还会到。先问收件人。再备个渠道，电话、微信群，或者另一个邮箱。你们公司有备用方案吗？
Render: renders/2026-11-13-msft-outage_2026-11-13_23-42-00.mp4 (xhs upload copy: renders/msft-outage-xhs.mp4).
What to improve next time: don't force 小Lin's "原因变了" reversal when a source only clarified (the reviewer caught "改口"); declare Chinese fonts with @font-face local() or check fails; give overlapping collage cards ~135 px vertical spacing; chips need white-space:nowrap.

## 2026-11-14 — 为什么说，Agent 的产品是 Harness，不是模型？ (waiting for Michael's review)
Platform: xhs · Length: 48.4 s · Folder: videos/2026-11-14-harness · Style: B · screen tutorial (dark editor window "harness-notes.md") with 小Lin说-style teaching cards (credited article card + highlighter, term = plain words, horse/harness analogy, opinion labeled 我觉得)
Teaches the WeChat article "Harness才是产品：生产级AI Agent设计的12个要点" (忽南忽北Wq, 2026-10-21), credited on screen. Michael first asked for his avatar; HeyGen had no twin (free plan, none created), so he chose no-avatar mode. Script 2 of 2 (reviewer's pick). One HeyGen take, zh, pace 0.92, karaoke + push, music bed reused from how-i-make plus 6 sound cues.
Script: 做 Agent，真正的产品其实不是模型。最近读到一篇讲 Agent 架构的长文，说的就是 Harness。Agent 是能自己调工具办事的 AI，Harness 是模型周围的一切。好比模型是马，Harness 是马具。马具不会让马更聪明，但能让它真正干活。比如工具别全塞给模型，让它按任务去找。知识按需加载，先看名字，用到再读全文。高风险操作由系统拦住，不靠模型在聊天里问一句。我用的 Claude Code 也是这样，技能按需加载，危险操作先确认。但是只有五个工具、任务又短的小应用，直接给就行。我觉得，模型会换，Harness 才留得下。你做 Agent 最头疼哪一块？
Render: renders/2026-11-14-harness_2026-11-14_00-14-05.mp4
What to improve next time: in zsh write `${F}[v]` in ffmpeg filter strings (`$F[v]` is read as an array index and the mix fails silently behind `&&`); mp.weixin.qq.com blocks plain fetches but opens in the built-in browser; the article's company examples (funding, product launches) were left out because we couldn't verify them.

### 2026-11-14 — Harness re-styled: preset E "Sticky-note whiteboard" (published on Xiaohongshu 2026-11-14)
Render: renders/2026-11-14-harness-sticky_2026-11-14_00-19-16.mp4 (xhs upload copy: renders/harness-sticky-xhs.mp4). Note: x-assistant/xhs-harness-post.md.
Michael's feedback on the dark version: change the style, that one has been used many times. Same take, script, timing and audio mix (no new HeyGen call); only the visuals changed. New preset E added to brand/DESIGN.md: white dotted board, colored sticky notes, taped paper, red marker badges, drawn rings. Folder: videos/2026-11-14-harness-sticky · Length 48.4 s. The dark version is untouched in videos/2026-11-14-harness/.
What to improve next time: before building, list which looks the platform has already had (dark HUD ×3 on xhs by now) and pick an unused one first; this Mac has no Chinese handwriting font, so "hand-written" looks must rely on notes, tape and drawn strokes, not type.

## 2026-11-14 — 你敢让 Agent 在你电脑上自己跑命令吗？（开源 Harness 四大流派）(published on Xiaohongshu 2026-11-14)
Platform: xhs · Length: 53.4 s · Folder: videos/2026-11-14-harness-anime · Style: F · anime story (new preset: full-frame AI anime pictures, four characters for the four schools, dojo-sign banners, speed lines, karaoke captions)
Teaches the WeChat article "开源 Agent Harness 四大流派：OpenHands / DSH / Pi / Hermes" (公众号 AI汇览, 2026-10-18), credited on a card in scene 2 and in the footer. Facts come from the article only; the four projects were not checked first-hand, so DSH stays "官方说" and the script says "这四个我没用过，只是转述". Script 2 of 2 (reviewer's pick, Michael chose it). One HeyGen take, zh, pace 0.92. 7 Buzzy images (Nano Banana 2), no retries; the group shot was the reference image for the four single-character pictures. Music bed reused from how-i-make plus 6 sound cues.
Script: 你敢让 Agent，在你电脑上自己跑命令吗？最近读到 AI 汇览的一篇文章，讲开源 Harness 的四大流派。Harness，就是模型外面那层软件。工位派 OpenHands，管活在哪儿跑。注意，不开沙箱，它就直接跑在你机器上。插件派 DSH，官方说一切皆插件。但卸载插件，撤不回它做过的事。极简派 Pi，核心很薄，故意不做子 Agent。它没有内置权限系统，沿用启动者的权限。成长派 Hermes，会从经验里攒技能。可这是记忆，不是训练模型，也会记错。文章说，这只是一种看法，特点会重叠。这四个我没用过，只是转述。我每天用 Claude Code，危险操作会先问我。选哪派，先看你卡在哪。你最近一次没敢让 Agent 继续执行，卡在哪一步？
Render: renders/2026-11-14-harness-anime_2026-11-14_12-06-07.mp4 (xhs upload copy: renders/harness-anime-xhs.mp4). Note: x-assistant/xhs-harness-anime-post.md.
What to improve next time: ask the image model for the subject larger in frame (the characters came out small, so every scene needs a 1.2–1.9× camera zoom); cards must not repeat the caption (changed four of them to add a detail from the article instead); a card needs about 0.5 s + 0.3 s per word on screen, so place it on an earlier spoken word when the scene is short; keep the footer under about 40 characters or it runs off the right edge.

## 2026-11-14 — 新加坡收入最高的 10 个行业 (published on Xiaohongshu 2026-11-14)
Platform: xhs · Length: 43.1 s · Folder: videos/2026-11-14-sg-top-income · Style: A · market news, chart-led (one ranked bar chart that stays on screen and grows bar by bar on each spoken name, a red median line, a "只有 5 个" stamp)
Facts: MOM Labour Force in Singapore 2025, Table C5 (median gross monthly income of full-time residents, incl. employer CPF), read from the two official Excel files with code; see RESEARCH.md. The catch-all "Others" group (6,362) is left out of the ranking and named in the chart footer. Script 2 of 2 (reviewer's pick, Michael chose it). One HeyGen take, zh, pace 0.92, karaoke + push + cut. Music bed reused from how-i-make plus 5 sound cues.
Script: 你猜，新加坡哪个行业，收入最高？第一名，金融与保险，中位数九千二百五十八新币。第二，信息与通讯。第三，公共行政与教育。第四到第七，专业服务，制造业，医疗与社会服务，批发与零售。第八到第十，艺术娱乐与休闲，房地产服务，建筑业。全行业的中位数，是五千七百七十五新币。这十个里，只有前五名高过它。数据来自新加坡人力部，二零二五年。只算全职的公民和永久居民，含雇主公积金。这是整个行业的数字，不是职位工资。你觉得，自己的行业排第几？
Render: renders/2026-11-14-sg-top-income_2026-11-14_23-04-09.mp4
What to improve next time: a layer that must stay across several sentences (the chart) lives outside the .scene divs and is shown and hidden by hand with word anchors; AT keys are single Chinese characters, so index.html has an at("短语") helper that finds a spoken phrase instead of counting "业.3"; keep bar value labels clear of any line drawn across the chart.

## 2026-11-15 — 微软宕机，是被黑了吗？（根本原因后续）(APPROVED, published on Xiaohongshu 2026-11-15)
Platform: xhs · Length: 58.4 s · Folder: videos/2026-11-14-msft-root-cause · Style: E · sticky-note whiteboard as an incident board (cause timeline, pipe analogy, 12-server grid, duration bar that stretches left to Microsoft's earlier start, 5 workday tiles)
Follow-up to 2026-11-13 微软宕机20多小时. Facts in RESEARCH.md: Microsoft's preliminary cause (earlier network capacity upgrade, surfaced after a recent network change; "not related to cyber or AI / agents"), read via an admin-center mirror and press quotes, so everything is labeled 初步 / 意译. Script 2 of 2 (reviewer's pick; Michael chose it over Telegram). One HeyGen take, zh, pace 0.92, karaoke + push. Music bed reused from how-i-make (looped) plus 8 sound cues.
Script: 微软宕机，是被黑了吗？微软的初步原因说，不是，也和 AI 无关。上次视频时，原因还没公布，这是更新。官方说，是之前网络扩容留下的问题。扩容，就是给网络加容量。它一直没事，直到最近一次网络改动，才暴露。比方，水管接头装歪了，平时不漏，后来换了个阀门，就漏了。具体是哪个问题，微软没说，所以现在只是初步原因。过程是这样：服务器没过健康检查，掉线了。剩下的更吃力，重启回来的，一来流量又倒。上次我说二十多个小时，是从公告发出算起。微软记录的起点更早，一共三十小时零五分。现在已恢复。微软承诺五个工作日内出最终报告，大约下周。我觉得，大故障常出在自己的改动，不一定是攻击。你觉得，公司该不该公开改动细节？
Render: renders/2026-11-14-msft-root-cause_2026-11-15_00-22-30.mp4 (xhs upload copy: renders/msft-root-cause-xhs.mp4). Note: x-assistant/xhs-msft-root-cause-post.md.
What to improve next time: an English acronym is one AT key ("ai"), so the at("短语") helper can't find it; use AT["ai"] directly. Stamps that sit on top of text need `data-layout-ignore` or check reports content_overlap. Run `check --json` with all output sent to /dev/null and read the saved report, or the progress lines flood the terminal.

## 2026-11-15 — 英伟达 vs AMD，谁更能涨？ (APPROVED, published on Xiaohongshu 2026-11-15)
Platform: xhs · Length: 56.9 s · Folder: videos/2026-11-15-nvda-vs-amd · Style: A · market news, chart-led (log-scale "$1 since 1999" line chart, 2016 bars, drawdown cards, 2026 columns, "since the 6 Oct high" chart, two paraphrased news cards, earnings calendar tile, two "我觉得" outlook cards)
Asked over Telegram. Data: Yahoo Finance daily adjusted closes to 2026-11-13, see RESEARCH.md and data/analyze.py. `index.html` is generated: edit `template.html.txt`, run `build.py`, then `sync.py --karaoke --push --cut`. Script written and checked by Claude in the main session (no scripter/reviewer agents, no script pick by Michael). One HeyGen take, zh, pace 0.92. Music bed reused from how-i-make (looped) plus 7 sound cues.
Script: 英伟达和 AMD，谁更能涨？我拉了上市以来的数据。一九九九年英伟达上市那天，各投一块钱。到今天，英伟达是四千三百块，AMD 只有五十块。但从二零一六年算，两家几乎打平，都是两百倍左右。代价是，英伟达最深跌过九成，AMD 跌过百分之九十七。今年反过来了，AMD 涨了一倍半，英伟达跌了百分之十二。十月六号两家同创新高，之后英伟达连跌六周，跌了三成。先是芯片股回调，十二号 CEO 黄仁勋又辞职。接下来，先看十七号英伟达的财报。我觉得，英伟达跌得急，短线可能反弹。但新 CEO 没定，难回高点。AMD 势头强，可估值更贵，两周里四次单日涨跌超一成。这只是我的看法，不是投资建议。你更看好谁？
Render: renders/2026-11-15-nvda-vs-amd_2026-11-15_00-41-26.mp4 (xhs upload copy: renders/nvda-vs-amd-xhs.mp4). Note draft: x-assistant/xhs-nvda-vs-amd-post.md.
What to improve next time: stooq.com now sits behind a bot check, so use Yahoo's chart endpoint for prices; a second root-level .html with data-composition-id fails check, so keep templates as .html.txt; captions that show digits for a longer spoken number ("97%" for 百分之九十七) leave karaoke targets missing, so show the spoken form.

## 2026-11-15 — AI Agent一直在线？5个部件看懂 (APPROVED, published on Xiaohongshu 2026-11-15)
Platform: xhs · Length: 58.2 s · Folder: videos/2026-11-15-always-on-agents · Style: G · app-UI tutorial (new preset: chapter bar with five pills, a mock app screen per idea, a real screenshot of the article in a browser window, 一图看懂 cheat-sheet ending with 收藏这张图)
Teaches Anthropic's article "Building always-on agents" (William Hu, 2026-11-13); facts in RESEARCH.md. Script 1 of 2 (reviewer's pick, Michael chose it). One HeyGen take, zh, pace 0.92, karaoke + push. Music bed reused from how-i-make plus 7 sound cues. The storyboard was planned in E; Michael asked for a tutorial-only style after hearing the voice, so G was designed and built instead.
Script: 你的 Agent 看着一直在线，其实大部分时间在睡觉。这是 Anthropic 官方文章讲的，我用大白话讲一遍。一次运行就四步：事件来了，醒来干活，写回记录，接着睡。睡着的时候，一个 token 都不花。它靠五个部件。第一，收件箱。所有触发先排队，像前台收信。第二，闹钟。到点只往收件箱丢一条，不直接开跑。第三，记忆。就是一堆文件，只记它自己查不到的。第四，权限。每次调工具，放行、拦下，或者等你点头。第五，发件箱。发消息，这次不打扰你，或者先问你一句。文章说，风险最大的是权限。它拿着你的权限，没人盯着就在跑。所以密钥不交给它，由外面的代理来填。我每天用 Claude Code，所以想把这篇学明白。你最想让 Agent 在后台替你守着什么？
Render: renders/2026-11-15-always-on-agents_2026-11-15_09-49-54.mp4 (xhs upload copy: renders/always-on-agents-xhs.mp4). Note: x-assistant/xhs-always-on-agents-post.md.
What to improve next time: the nested `claude -p` in heygen_take.sh hit the default model's usage limit, so it now runs on Sonnet (TAKE_MODEL to override); an app-screen card must have its rows in at the start of its scene, not on a later word, or it sits empty for a second; a chapter bar and a cheat sheet that span several scenes live outside the .scene divs and are faded by hand.

## 2026-11-15 — 我的 Always-on Agent 实操（续集）(APPROVED v2, published on Xiaohongshu 2026-11-15 12:13)
Platform: xhs · Length: 59.9 s · Folder: videos/2026-11-15-stats-agent · Style: G · app-UI tutorial (same preset as the previous video on purpose: it's the follow-up, 理解 → 实操)
Shows the stats agent in agents/stats-agent built for real: the inbox table rows, the launchd timer, the 4 memory files, the allow-list, the outbox, the Full Disk Access pitfall, Michael's real Telegram message (cropped, no header), and the cost of the two runs. Facts in RESEARCH.md. Script 2 (the reviewer's pick, which Michael chose and asked to frame as a follow-up). One HeyGen take, zh, pace 0.92, karaoke + push. Music bed reused from how-i-make plus 7 sound cues.
Script: 给后台 Agent 开最省事的权限，我试过，没用。上个视频讲我的理解，这次是真实操：照 Anthropic 的文章，做了个盯小红书数据的 Agent。它看笔记发出后的二十四小时，值得说才发 Telegram。收件箱是个 SQLite 表。闹钟是 launchd，每十分钟看一次，没事就不叫醒模型。记忆是四个文件。权限是白名单，只读 Chrome，命令行和上传都拒绝。模型只给结果，数据特别好或特别差，才发提醒。问题来了：Mac 不让后台任务读文档文件夹。我开过完全磁盘访问权限，没解决。而且每个 Python 脚本，都能看所有文件。于是我把它搬进自己的文件夹，这个权限就用不着了。这是它发我的真实消息，最新五条笔记的数据。今天两次真跑，分别约两毛和三毛五美元。代码开源在 GitHub。如果是你，会开完全磁盘访问吗？
Render: renders/2026-11-15-stats-agent_2026-11-15_11-52-00.mp4
What to improve next time: the repo restructure broke the voice-video scripts' ffmpeg path (they used abspath through the .claude/skills symlink); fixed with realpath and one more `..`. The at() helper now splits English words, so at("telegram") works.
v2: Michael found the opening "最省事的权限" confusing (it named a permission the viewer hadn't met yet). Reordered so the story runs in order: result first (an Agent that watches my Xiaohongshu data), then 上集理解 → 这集实操, the five parts, the pitfall (now introduced as 做的时候踩了个坑), the real Telegram message, cost, and the question 你会让一直在线的 Agent，替你盯什么？ New HeyGen take, pace 0.92, 58.1 s. Render: renders/2026-11-15-stats-agent_2026-11-15_12-09-10.mp4. v1 kept in v1/.
What to improve next time: don't open on a detail the viewer can only understand later; open on what the thing does for them.

## 2026-11-15 — Anthropic 怎么做 Always-on Agent（工程解读 01，长视频精读）(draft, waiting for Michael)
Platform: xhs · Length: 209.4 s (3:29) · 16:9 · Folder: videos/2026-11-15-always-on-deep-dive · Style: H · article deep-dive (first video from the article-explainer skill)
Source: Anthropic "Building always-on agents" (William Hu, 2026-11-13), https://claude.com/resources/articles/building-always-on-agents. Facts in RESEARCH.md; 7 figures captured from the page into assets/. Outline approved; script approved with the "上次我用一分钟…" line removed (Michael wanted a standalone video, not a follow-up). 16 slides in 8 chapters: opening (78% / 40% cost bars), 一次 run, 收件箱, 定时器, 记忆, 权限, 发件箱, 合起来 + 留个问题.
Voice: 8 HeyGen chapter takes (takes.py split/merge, 0.7 s gaps), pace 0.92, no karaoke, no push. No music. index.html is generated: edit build.py, then run it and sync.py.
Render (v1, kept in v1/): 2026-11-15-always-on-deep-dive_2026-11-15_17-47-29.mp4. v2 render: renders/2026-11-15-always-on-deep-dive_2026-11-15_17-57-42.mp4 (216.9 s) (xhs upload copy: renders/always-on-deep-dive-xhs.mp4; cover: renders/cover.png). Note draft: x-assistant/xhs-always-on-deep-dive-post.md.
What to improve next time: a big number label on a tall bar can hit the heading above it (78% did); check every slide's busiest frame, not only its middle. Many captions are flagged line_unread because they follow the voice at speaking pace; that is expected here.
v2: Michael asked to drop the closing disclaimer ("没有测这套架构本身的效果" sounded like he hadn't tested anything) and instead briefly introduce the stats agent he posted today. New last line: 我照着这篇文章，自己做了一个一直在线的 Agent，替我盯小红书笔记的数据。收件箱是一张 SQLite 表，闹钟是 launchd，记忆是四个文件，值得说才发 Telegram。细节在我上一条视频里。+ the question. Only chapter 7 was re-recorded; the ending slide shows a 我照着做了一个 card with four part → tool chips above the question. Note updated to match.
v3: Michael asked to replace 细节在我上一条视频里 with 细节开源在 GitHub 上，地址在评论区, and to show the Telegram screenshot as the demo result. The ending is now two slides: 我照着做了一个 (2x2 part → tool grid, the real Telegram message from videos/2026-11-15-stats-agent/assets/telegram.png with a 真实消息 stamp, a GitHub chip) and the 留个问题 card. Chapter 7 re-recorded again. Render: renders/2026-11-15-always-on-deep-dive_2026-11-15_18-05-29.mp4 (220.8 s); v1/ and v2/ keep the earlier renders.

## 2026-11-15 — How Anthropic builds always-on agents (English, Chinese subtitles) (published on Xiaohongshu and X 2026-11-15)
Platform: xhs + x · Length: 218.4 s (3:38) · 16:9 · Folder: videos/2026-11-15-always-on-deep-dive-en · Style: H · article deep-dive
Same content as the approved Chinese v3 (videos/2026-11-15-always-on-deep-dive), translated: English voice (8 HeyGen chapter takes, en, pace 0.92) and English slides, with Chinese subtitles in the caption band. Each subtitle is a <div class="cap" data-say="<English clause>">中文</div>, so sync.py times the Chinese text on the English words; this worked first time. index.html and script.json are generated by build_en.py (it reuses the CSS from the Chinese build.py).
Render: renders/2026-11-15-always-on-deep-dive-en_2026-11-15_18-40-54.mp4 (upload copy: renders/always-on-deep-dive-en-upload.mp4, 4.7 MB). Notes: x-assistant/xhs-always-on-deep-dive-en-post.md; X post logged in x-assistant/posts.md.
What to improve next time: at("…") anchors must use whole HeyGen words; hyphenated words come back as one word ("long-horizon" → AT["longhorizon"]), so anchor on a plain word next to them. X accepted a 3:38 video on this account, so the 2:20 free-tier limit was not a problem.

## 2026-11-15 — AI 抢走工作了吗？Anthropic 查了数据 (v2 APPROVED, published on Xiaohongshu 2026-11-16)
Platform: xhs · Length: 55.5 s · Folder: videos/2026-11-15-ai-jobs · Style: C · bold type (one huge word or number per beat, new full-screen colour each scene, hard cuts, paper caption plate, source line on every scene)
Asked over Telegram as "the labour market impact of AI article Anthropic just published". No post newer than 16 Oct 2026 exists on Anthropic's Research, News, Institute or Economics pages (checked 2026-11-15), so the video uses "Labor market impacts of AI: A new measure and early evidence" (Massenkoff and McCrory, 2026-03-05) plus the 16 Oct posts "How employment is changing at Anthropic" and "The AI expectations gap". Michael was told this and asked to send a link if he meant another one. Facts were read by web-fetch subagents (paraphrased); numbers used: 94% vs 33% (computer and maths), programmers 75%, no clear unemployment rise since late 2022, ages 22–25 entry into exposed jobs about 14% slower and only barely significant, junior share of Anthropic technical staff 21% to 14%. One HeyGen take, zh, pace 0.92, karaoke + push + cut. Music bed reused from how-i-make plus 7 sound cues.
Script: AI 到底有没有抢走工作？Anthropic 查了数据。他们提出一个新指标：观测暴露度。对比的是，AI 理论上能做的，和人们真用来做的。计算机和数学类工作，理论上能做百分之九十四。实际用到的，只有百分之三十三。暴露最高的是程序员，覆盖率百分之七十五。研究发现，高暴露职业的失业率，没有明显上升。但有个小信号：二十二到二十五岁的人，进入这类岗位的速度，慢了百分之十四。研究说，这个结果刚刚勉强显著，别过度解读。十月的更新里，Anthropic 自己，初级技术员工占比，从百分之二十一降到百分之十四。但它是特殊的公司，不能代表整个经济。我觉得，目前更像招聘放缓，还不是大规模失业。你觉得，哪类岗位会先受影响？
Render: renders/2026-11-15-ai-jobs_2026-11-15_23-27-37.mp4 (xhs upload copy: renders/ai-jobs-xhs.mp4). Note draft: x-assistant/xhs-ai-jobs-post.md.
What to improve next time: check the title length with count.py BEFORE telling Michael the title (it was 23, then 21, then fixed to 19); a full-screen scene must not use `visibility:visible` in CSS (lint error gsap_fullscreen_overlay_starts_visible), let the sync block show it; give a scene colour strip below the source bar enough height (480 px).

Version 2 (2026-11-15): Michael said the per-occupation percentages were missing and important. Added a ranked chart of Figure 3 "Most exposed occupations" (exact values read from the article's table in Chrome: programmers 74.5, customer service 70.1, data entry 67.1, medical records 66.7, market research 64.8, sales reps 62.8, financial analysts 57.2, software QA 51.9, information security 48.6, computer user support 46.8) plus the 30% zero-exposure note. Figure 2 (radar by occupation category) has no printed values, so only the values stated in the text are used. New script and take (12 sentences, 62.3 s). v1 kept in v1/. Render: renders/2026-11-15-ai-jobs_2026-11-15_23-36-36.mp4 (upload copy: renders/ai-jobs-v2-xhs.mp4).
What to improve next time: read the article's own figures first (the Anthropic page shows Figure 3 as a table image that Chrome can zoom; PDFs from WebFetch come back as raw bytes and this Mac has no pdftoppm), instead of relying on a summary of the text; when a viewer asks for "the numbers", put every one on screen and speak only the first and last.
Published note: tags needed care. Typing "#tag" + Return picks the FIRST suggestion, which can be a different topic ("#职场" gave "职场经验howto"; "#AI" offers "新建话题" first). Take a screenshot after each tag and click the suggestion whose name matches exactly, then read the tags back from the editor text.

## 2026-11-16 — Anthropic：Agent 记忆怎么做（工程解读 02，长视频精读）(draft, waiting for Michael)
Platform: xhs · Length: 384.4 s (6:24) · 16:9 · Folder: videos/2026-11-16-agent-memory · Style: H · article deep-dive
Source: Anthropic Engineering "The components of agent memory" (Lance Martin, 2026-11-06), https://www.anthropic.com/research/components-of-agent-memory. Facts in RESEARCH.md; 6 figures (1, 3, 4, 7, 10, 14) screenshotted from the page into assets/. Asked over Telegram ("make a tutorial video based on this article"). Outline approved; script approved as written (14 slides, 8 chapters + opening); voice approved after the first 92 s.
Voice: 9 HeyGen chapter takes (takes.py split/merge, 0.7 s gaps), pace 0.92, no karaoke, no music. 1,860 characters came out at 6:24, not the 5.6 min I estimated (chapter gaps and pace add time). index.html is generated: edit build.py, run it, then sync.py.
Render: renders/2026-11-16-agent-memory_2026-11-17_08-58-43.mp4 (xhs upload copy: renders/agent-memory-xhs.mp4, 6.6 MB; cover: renders/cover.png). Note: x-assistant/xhs-agent-memory-post.md.
What to improve next time: (1) a usage limit hit mid-run and chapters 5-8 failed; takes.py keeps finished chapters, so only rerun the failed ones. (2) heygen_take.sh's nested session retypes words.json by hand, so spot-check it. (3) caption ids are c0..cN: never give a slide element an id like c13 (my chip vanished until I renamed it). (4) the subagent that read the page returned figure numbers that were not in the text; only the ones I read off the images were used.

## 2026-11-17 — 新加坡工作准证全解析2027 (published on Xiaohongshu 2026-11-17)
Platform: xhs · Length: 319.9 s (5:19) · 9:16 · Folder: videos/2026-11-17-sg-work-passes · Style: G · app-UI tutorial (29 scenes, chapter bar of 5 pills, mock cards, cheat-sheet ending)
Source: MOM and EDB pages read 2026-11-17 (facts and page dates in RESEARCH.md). Script SCRIPT.md (reviewed by video-reviewer, 19 fixes); voice: one take, "S Pass" written 艾斯 Pass so the S is a separate letter.
Render: renders/2026-11-17-sg-work-passes_2026-11-17_12-12-07.mp4 (xhs upload copy: renders/sg-work-passes-xhs.mp4, 8.4 MB). Note: x-assistant/xhs-sg-work-passes-post.md.
What to improve next time: the nested HeyGen session could not save words.json (shell approval); I pulled the audio URL and original_words from the saved MCP response. Plan the script to about 4 minutes (it came out 5:19, and 29 scenes took many rounds of layout fixes); add a real MOM screenshot if wanted.

## 2026-11-17 — 从零做一个 Agent · 第 1 集：循环 (published on Xiaohongshu 2026-11-17, landscape)
Platform: xhs · Length: 454.3 s (7:34) · 16:9 · Folder: videos/2026-11-17-agent-ep1-landscape · Style: H · article deep-dive + chart-draw diagrams (6 staged SVGs from diagrams.py). A vertical dark-editor version is in videos/2026-11-17-agent-ep1 (not posted; Michael chose landscape).
Source: Claude Code docs (how it works, agent loop, tools reference), Anthropic "Building effective agents"; code in series/agent-from-scratch/ep01 (agent.py, test_loop.py, demo outputs from a real deepseek-flash run). Script: series/EP1-SCRIPT.md (reviewed, 14 fixes). Voice: one take 7:34 pace 0.92.
Render: renders/2026-11-17-agent-ep1-landscape_2026-11-17_15-10-45.mp4 (upload copy renders/agent-ep1-landscape-upload.mp4). Note: x-assistant/xhs-agent-series-ep1-post.md.
What to improve next time: the nested HeyGen session can't save words.json (needs shell approval), so I extract the audio URL and original_words from the saved MCP response by hand; the sequence diagram's text is small (8 messages in one slide); 7:34 vs the 8 min target.
Update 2026-11-17 (episode 1, landscape): cover restyled from green to the beige/orange look of the chart-draw diagrams (Michael's request); master re-rendered as renders/2026-11-17-agent-ep1-landscape_2026-11-17_17-30-53.mp4 (upload copy renders/agent-ep1-landscape-upload.mp4, 9.5 MB). The live Xiaohongshu note keeps the earlier render on purpose. The old render is in renders/old/. An English script exists (series/EP1-SCRIPT-EN.md) but no English video was made.

## 2026-11-17 — 从零做一个 Agent · 第 2 集：工具 (published on Xiaohongshu 2026-11-17, landscape)
Platform: xhs · Length: 430.5 s (7:11) · 16:9 · Folder: videos/2026-11-17-agent-ep2 · Style: H · article deep-dive + 8 staged chart-draw diagrams (diagrams.py)
Source: Claude Code docs (tools reference, Edit/Bash behaviour), Anthropic tool-writing engineering article; code in series/agent-from-scratch/ep02 (agent.py, test_tools.py, demo runs run-fix and run-recover with deepseek-flash). Script: series/EP2-SCRIPT.md (v2, reviewed). Voice: one take, pace 0.92.
Render: renders/…18-02-15.mp4 (upload copy renders/agent-ep2-upload.mp4, 8.8 MB, volume -1.5 dB). Note: x-assistant/xhs-agent-series-ep2-post.md.
What to improve next time: the ep2 voice was not explicitly confirmed before posting (Michael approved the note text and said post); the note says the repo is not public yet, so edit it once the repo is public.

## 2026-11-17 — 从零做一个 Agent · 第 3 集：笔记 (scheduled on Xiaohongshu for 2026-11-18 09:00)
Platform: xhs · Length: 423.3 s (7:03) · 16:9 · Folder: videos/2026-11-17-agent-ep3 · Style: H · article deep-dive + 5 staged chart-draw diagrams (diagrams.py)
Source: Claude Code docs (Memory, Best practices), Anthropic prompting guide (system prompt role); code in series/agent-from-scratch/ep03 (agent.py, test_prompt.py, evals.py, demo runs with deepseek-flash). Script: series/EP3-SCRIPT.md (v2, reviewed, 15 fixes), research notes series/EP3-RESEARCH.md. Voice: six chapter takes merged, pace 0.92.
Render: renders/2026-11-17-agent-ep3_2026-11-17_22-05-45.mp4 (upload copy renders/agent-ep3-upload.mp4, 9.0 MB, volume -1.5 dB). Note: x-assistant/xhs-agent-series-ep3-post.md. Article and diagrams are in the repo (articles/ep03-system-prompt-and-notes.md).
What to improve next time: the chapter 2 take failed on the first try and worked on the second; the terminal slides for the two demo runs are small (15 lines at 26 px); the repo's articles were edited on GitHub by Michael (byline), so pull before pushing.

## 2026-11-17 — 从零做一个 Agent · 第 4 集：权限 (scheduled on Xiaohongshu and YouTube for 2026-11-18 12:00)
Platform: xhs · Length: 445.5 s (7:25) · 16:9 · Folder: videos/2026-11-17-agent-ep4 · Style: H · article deep-dive + 7 staged chart-draw diagrams (diagrams.py)
Source: Claude Code docs (Permissions, Permission modes, Security, Best practices, Settings); code in series/agent-from-scratch/ep04 (agent.py gate, test_permissions.py, demos.py, demo runs: injection 12 real runs, fooled scripted model, fatigue 6 runs). Script: series/EP4-SCRIPT.md (v2, reviewed, 19 items), research notes series/EP4-RESEARCH.md. Voice: five chapter takes merged, pace 0.92.
Render: renders/2026-11-17-agent-ep4_2026-11-17_23-35-51.mp4 (upload copy renders/agent-ep4-upload.mp4, 9.1 MB). Note: x-assistant/xhs-agent-series-ep4-post.md. Article and diagrams pushed to the repo (articles/ep04-permissions.md).
What to improve next time: the video does not mention that our project rule file is loaded without a trust step (the article does); the Y/A/N cards appear late in the scene; the "fooled model" is scripted, so the slides say so on screen.

## 2026-11-18 — 从零做一个 Agent · 第 5 集：上下文 (scheduled 2026-11-18 19:00 on Xiaohongshu and YouTube)
Platform: xhs (+ YouTube if he wants) · Length: 358.1 s (5:58) · 16:9 · Folder: videos/2026-11-18-agent-ep5 · Style: H · article deep-dive + 5 staged diagrams (diagrams.py, incl. the real tokens-per-turn chart)
Source: Claude Code docs (Context window, How Claude Code works, Costs, Commands), Anthropic engineering post "Effective context engineering for AI agents", Claude API docs (context windows, token counting, context editing); code in series/agent-from-scratch/ep05 (agent.py context manager, test_context.py, demos.py; 12 real DeepSeek runs in demo/repeat). Script: series/EP5-SCRIPT.md (v2, reviewed, 24 items), research notes series/EP5-RESEARCH.md, outline series/EP5-OUTLINE.md. Voice: nine chapter takes merged, pace 0.92.
Render: renders/2026-11-18-agent-ep5_2026-11-18_13-46-12.mp4 (upload copy renders/agent-ep5-upload.mp4, 7.9 MB). Note: x-assistant/xhs-agent-series-ep5-post.md.
Notes: HeyGen no longer accepts voice_model heygen-voice-1-turbo-free; heygen_take.sh now leaves the model out (plugin avatar-video 0.3.1). Only 3 real runs per setup; the "both" setup failed once (60-turn limit), clearing alone failed in the first version until the system prompt told the model to write findings in its replies.
What to improve next time: many slides are cards on a mostly empty stage; the chart shows only the first run of each setup; the humanizer pass was not run on the note.

## 2026-11-19 — 从零做一个 Agent · 第 6 集：计划模式和任务清单 (published 2026-11-19 on Xiaohongshu and YouTube)
Platform: xhs + YouTube · Length: 313.4 s (5:13) · 16:9 · Folder: videos/2026-11-19-agent-ep6 · Style: H · article deep-dive + 3 staged diagrams (diagrams.py)
Source: Claude Code docs (Permission modes, Interactive mode, Tools reference, Best practices), Anthropic engineering post "Effective harnesses for long-running agents"; code in agent-from-scratch/ep06 (agent.py plan mode + todo_write, test_plan.py, demos.py; real DeepSeek runs in demo/: work 5 per setup, hard 5, easy 3). Script: series/EP6-SCRIPT.md, research series/EP6-RESEARCH.md, outline series/EP6-OUTLINE.md. Voice: ten chapter takes merged, pace 0.92.
Render: renders/2026-11-19-agent-ep6_2026-11-19_00-25-15.mp4 (upload copy renders/agent-ep6-upload.mp4, 6.4 MB). Notes: x-assistant/xhs-agent-series-ep6-post.md, x-assistant/yt-agent-series-ep6-post.md.
Result: plain 59/60 (mean 15.2 turns), todo 60/60 (29.6), plan+todo 60/60 (27.2); only 5 runs per setup, so no claim that the list is more accurate; the list roughly doubles the turns.
What to improve next time: ep06 code and article are not on GitHub yet; the humanizer pass was not run on the texts; no real "plan never checked off" case could be shown.

## 2026-11-19 — 从零做一个 Agent · 第 6 集 v2：计划模式和任务清单（重做，本地版，未发布）
Platform: xhs + YouTube (PUBLISHED 2026-11-19; XHS old note and old YouTube video deleted first) · Length: 326.8 s (5:27) · 16:9 · Folder: videos/2026-11-19-agent-ep6-v2 · Style: H · article deep-dive + 7 staged diagrams (4 new concept diagrams D1-D4: no-plan agent, plan mode vs diving in, task list states, before/during/after)
Why: Michael (2026-11-19): v1 never explained what plan mode and the task list are, why an agent needs them, or how they help; viewers don't know them. v1 (ep6) was deleted from YouTube the same morning; the XHS note is still up (Michael: don't delete yet, update locally first).
Script: series/EP6-SCRIPT.md (v2, reviewed by video-reviewer, Michael OK'd 2026-11-19); v1 kept as series/EP6-SCRIPT-v1.md. Numbers re-checked against ep06/demo/*.json. Voice: eleven chapter takes merged, pace 0.92.
Render: renders/2026-11-19-agent-ep6-v2_2026-11-19_09-33-45.mp4 (18.5 MB). Added later at Michael's request: 3 test-intro slides before the results (repo and 12 faults, task and scoring, the three setups); before/after code slides for the two pitfalls (the first-version code was never saved, so the left side was rewritten with both bugs put back and verified: test 1 and test 6 of test_plan.py fail on it, all pass on the real agent.py; file in assets/first-version-agent.py). Status: waiting for Michael's verdict.
What to improve next time: shorter than v1 (4:20 vs 5:13) because the explainer chapters are tight; the humanizer pass was not run; chips under diagrams are small.

## 2026-11-21 — 从零做一个 Agent · 第 12 集：测试和调试
Platform: xhs + YouTube (PUBLISHED 2026-11-21, public now) · Length: 500.3 s (8:20) · 16:9 · Folder: videos/2026-11-21-agent-ep12 · Style: H · article deep-dive + 8 staged diagram sets (+ 8 card scenes)
Source: Anthropic Engineering, "Demystifying evals for AI agents" (2026-01-09) + Claude Code docs (CLI reference read in full) + our own eval harness: 4 tasks x 2 setups x 5 trials = 40 real runs (DeepSeek).
Script: series/EP12-SCRIPT.md (36 slides, reviewed by video-reviewer, 8 fixes applied, Michael OK'd 2026-11-21). Numbers by code: facts.py -> facts.json (check_facts clean for script and both post texts). Voice: nine chapter takes merged, pace 0.92.
Render: renders/2026-11-21-agent-ep12_2026-11-21_11-01-24.mp4 (26.8 MB). YouTube: https://youtu.be/bruLz7bm0P8.
Result of the test shown: the one-sentence change did not help (base 20/20, with the sentence 18/20; tasks too easy, baseline saturated). Real pit: a rigid grader failed a correct answer.
What to improve next time: the humanizer pass was not run on the post texts; the XHS title was 21 characters and needed one comma removed; harder tasks would let a change show a difference; the contact sheets are labelled by time, not slide number.

## 2026-11-21 — 从零做一个 Agent · 第 13 集（终章）：把它们接在一起
Platform: xhs + YouTube (PUBLISHED 2026-11-21, public now) · Length: 687.9 s (11:28) · 16:9 · Folder: videos/2026-11-21-agent-ep13 (+ videos/2026-11-21-agent-ep13-demo for the recorded terminal session) · Style: H · article deep-dive + 10 chapters, 51 slides, one persistent terminal window in chapter 05
Source: Claude Code docs (interactive mode, how it works, sessions, checkpointing, commands, security, sandboxing, sub-agents, headless) + Anthropic streaming docs + our own chat loop (agent-from-scratch/ep13: repl.py, agent.py, 38 checks with a fake model, 30 real runs on DeepSeek, a real recorded terminal session).
Script: series/EP13-SCRIPT.md (51 segments, reviewed by video-reviewer, 8 fixes; Michael OK'd 2026-11-21). Numbers by code: facts.py -> facts.json. Voice: ten chapter takes plus the demo narration take (reused), pace 0.92. YouTube: https://youtu.be/yhImrMlX79o.
Also made: a series 2 plan (series/SERIES2-PLAN.md, a draft: enterprise-class AI agent, 13 episodes) and research notes (SERIES2-RESEARCH.md).
Results shown: kept chat vs fresh: "list the files you changed" 5/5 vs 0/5; streaming first text 5.1 s vs 7.04 s, total 7.44 vs 7.04; Ctrl+C repair 4/5 vs 0/5; resume 5/5.
What to improve next time: the humanizer pass was not run on the post texts; segment 18 ("不用 API key 就能跑") can read as if the whole test needs no key (it means the 38 checks with a fake model); two heygen_take.sh nested sessions could not save big responses (recovered from the saved response); the Ctrl+C was simulated by raising KeyboardInterrupt in the real-run test (the recorded demo used a real Ctrl+C byte); the 720p upload copy is soft (11-minute video under the 10 MB upload limit).

## 2026-11-24 · agent-s2-intro (series 2 intro: 企业级 Agent 导读)
Platform: xhs + YouTube (PUBLISHED 2026-11-24, public) · Length: 471.2 s (7:51) · 16:9 · Folder: videos/2026-11-24-agent-s2-intro · Style: series 2 dark console look (navy + cyan; series 1 stays cream and crimson)
Source: PRD v1.1, TRD v1.1, prototype v1.0 (public repo build-an-enterprise-class-agent) + series/SERIES2-VERIFICATION.md. Design only, nothing built; no run results shown.
Script: series/SERIES2-INTRO-SCRIPT.md (36 segments, reviewed by video-reviewer, all must-fix applied; Michael OK'd 2026-11-24). Voice: nine chapter takes, pace 0.92. YouTube: https://youtu.be/2yRzU4ov3Zs
What to improve next time: slides had an empty stage for 3 to 8 s at the start of some scenes (first element appeared on a late phrase); fixed by showing the first element at the first words. Chapter-bar colours are hard-coded in the template and had to be patched in build.py for the dark look. A "A P I" phrase did not match after the real voice, because HeyGen joins spaced capitals into "API".

## 2026-11-24 · github-top-skills (10 office-work skills on GitHub)
Platform: xhs + X (PUBLISHED 2026-11-24) · Length: 108.4 s (1:48) · 9:16 · Folder: videos/2026-11-24-github-top-skills · Style: G · app-UI cards (no avatar; countdown bar 10 to 1)
Source: GitHub API stars read 2026-11-24 about 12:30 SGT (candidates.json, table.md), READMEs (readmes/), SKILL.md counts by treeless clone. Michael chose list A (everyday knowledge work, 2026-11-24 "1") and asked for less grouping talk and no ending (sentences 31 to 33 cut).
Script: SCRIPT-v2-final-draft.md sentences 1 to 30 (reviewed by video-reviewer twice, all must-fix applied; Michael OK'd). Voice: one take, pace 0.92, 108 s.
What to improve next time: the first voice take failed to save (large response), recovered from the saved HeyGen tool-result file; a spaced "P P T" becomes "PPT" in the word timings so card phrases must use han words; the first sentence also contained "第十名", so the countdown bar appeared too early until I used the second occurrence; the repo list was built from topic searches only (stars change daily); the video is longer than the usual 30 to 35 s on X.

## 2026-11-24 · sg-education (Singapore public education for an international child, parents' guide)
Platform: xhs only (PUBLISHED 2026-11-24 about 19:35 SGT) · Length: 283.0 s (4:43) · 9:16 · Folder: videos/2026-11-24-sg-education · Style: G · app-UI cards (staircase diagram of the school ladder, chapter bar 全貌/怎么进/毕业后/学费, fee bars)
Source: official pages read 2026-11-24: MOE (international students, AEIS, S-AEIS, P1, fees press release 2023, courses, JAE), NUS UGTuition PDF, NTU tuition and important-dates pages, Singapore Polytechnic fees page. RESEARCH.md lists what is NOT confirmed (SMU fees, other four polytechnics, ITE and O-Level for international students, 2027 monthly fees).
Script: script.json, 34 lines (v2 29 lines approved by Michael, then 5 lines on N/O/A Level added at his request, option B). Voice: one take, pace 0.92. Earlier 4:03 version kept in v1-4min/.
What to improve next time: the research relied on subagent fetches, so quotes should be checked on the page; the HeyGen take failed to save again (recovered from the saved response); a topic with no existing tag (#新加坡留学) cannot be linked on Xiaohongshu, check topics before approving the text; the same preset G was used twice on one day; I wrote "English tip: none" twice against the rule; the first estimate of the new section's time was a guess, read times from timing.json.

## 2026-11-24 · psle-explained (PSLE explained for parents)
Platform: xhs only (PUBLISHED 2026-11-24 about 21:30 SGT) · Length: 172.5 s (2:52) · 9:16 · Folder: videos/2026-11-24-psle-explained · Style: G · app-UI cards (AL table, 3+2+1+2=8 sum, citizenship ladder, Posting Group table that builds row by row, chapter bar 是什么/怎么算/选学校/分组)
Source: SEAB (about-psle, important dates, 2026 exam timetable PDF), MOE (PSLE scoring system, S1 posting, how posting works, posting groups, Full SBB). RESEARCH.md: whether international students sit PSLE is NOT FOUND, so the line was cut at Michael's request.
Script: script.json, 32 lines (33 proposed, line on international students removed by Michael). Voice: one take, pace 0.92.
What to improve next time: scene cards with a head chip showed an empty white card before the first row; fixed by popping the card with its first row (rows_scene in build.py). The first contact sheets were sent before two small fixes (card 7 wrap, SEAB wording), so say so; the subagent first mislabelled 18 Dec as the PSLE results date, check dates on the page.

## 2026-11-25 · sg-edu-opinion (Singapore education: official data + Michael's view)
Platform: xhs only (SCHEDULED for 2026-11-25 12:30 SGT as v3) · Length: v3 133.5 s (2:14); v2 was 184.7 s (3:05) · 9:16 · Folder: videos/2026-11-24-sg-edu-opinion · Style: G · app-UI cards (PISA and TIMSS ranking tables, chapter bar 数据/改革/问题/我的看法)
Source: MOE PISA 2022 press release and Annex A1, TIMSS 2023 official exhibits, MOE parliamentary replies and COS 2025 (RESEARCH.md). Opinion lines are labelled on screen.
Script: script.json, 29 lines (v1 26 lines approved 2026-11-24, ranking-table lines 4, 7, 9 and cards approved 2026-11-25). Voice: one take, pace 0.92. Ending tail 1.8 s. Captions show digits.
Render: renders/2026-11-24-sg-edu-opinion_2026-11-25_09-17-14.mp4
Change 2026-11-25 (Michael: 去掉我的看法, keep the others): v3, 20 lines, opinion section (old lines 20-28) removed, line 2 reworded, 3 chapter tabs. Previous 29-line version kept in v2-with-opinion/. Cards sent for approval before the new voice take.
v3 APPROVED (script and cards, Michael 'OK' 2026-11-25) and rendered: renders/2026-11-24-sg-edu-opinion_2026-11-25_09-27-06.mp4, new voice take at pace 0.92; the v2 takes are in v2-with-opinion/.
What to improve next time: Michael dropped the opinion section after seeing the full video, so ask whether he wants an opinion part before writing one; the card text 「2024 年中一起」 reads like mid-2024, write 「从 2024 年的中一开始」 as in the post.

## 2026-11-25 · ai-words-cartoon (11 AI words explained with a cartoon robot)
Platform: xhs (rendered, waiting for Michael's verdict on the video, text and slot) · Length: 84.9 s (1:25) · 9:16 · Folder: videos/2026-11-25-ai-words-cartoon · Style: cartoon doodle (new look, drawn in SVG by build.py: cream dotted paper, ink outlines, a robot mascot, one chain from AI to Agent, cheat sheet at the end)
Request: Michael, Telegram, "cartoon style" for AI, AI Agent and common AI words. References seen on search pages only (RESEARCH.md).
Script: script.json, 14 lines, written without the video-scripter / video-reviewer agents; approved by Michael ("Okay", then "Ok" for the cards). Voice: one take, pace 0.92, the 0.93 s pause after line 1 cut by 0.42 s (.voice-heygen-full-0.92-trim). Ending tail 3 s.
Render: renders/2026-11-25-ai-words-cartoon_2026-11-25_09-51-13.mp4 (xhs upload copy: renders/ai-words-xhs.mp4)
What to improve next time: HeyGen may return "AI" as one word, so build.py matches beats letter by letter.

## 2026-11-25 · ai-words-manga (same script and voice as ai-words-cartoon, black-and-white manga)
Platform: xhs (rendered, waiting for Michael's verdict and slot) · Length: 84.9 s (1:25) · 9:16 · Folder: videos/2026-11-25-ai-words-manga · Style: manga (comic demo B, chosen by Michael over American comic and cute 4-panel; comic-demos/ in the cartoon folder): panels that appear on spoken words, screentone, speed lines, sound words, black caption bars, hard cuts
Render: renders/2026-11-25-ai-words-manga_2026-11-25_10-01-51.mp4 (xhs upload copy: renders/ai-words-manga-xhs.mp4). Post text: x-assistant/xhs-ai-words-cartoon-post.md (卡通 changed to 漫画).
This version replaces ai-words-cartoon, which was not posted.
What to improve next time: offer style demos before drawing all scenes; a speech balloon needs a visible speaker in the same panel.


## 2026-11-25 — AI words, whiteboard hand-drawing demo (one scene: Agent)
Platform: xhs · Length: 9 s · Folder: videos/2026-11-25-ai-words-handdraw-demo · Demo only, not posted.
Michael sent a Xiaohongshu whiteboard-drawing tutorial and asked for the AI words video in that style. Same voice (cut from the manga version), 1 line drawing + 1 green-screen hand (Buzzy, Nano Banana 2); `build.py` uncovers each drawing along a zigzag over its inked area with the hand following; `key.py` removes the green. Render: renders/2026-11-25-ai-words-handdraw-demo_2026-11-25_13-00-09.mp4.
v2 (same day): Michael said the arm was too long at the top left. Now a mirrored hand draws the left column and the right hand the right column, with a much smaller arm stretch (2.5, was 7). Render: renders/2026-11-25-ai-words-handdraw-demo_2026-11-25_13-03-51.mp4.
What to improve next time: bring the hand in from the nearest side so only a short arm shows; waiting for his verdict on v2.

## 2026-11-25 — AI words, whiteboard hand-drawing, full video
Platform: xhs · Length: 85 s · Folder: videos/2026-11-25-ai-words-handdraw · APPROVED (Michael: "Post it on xhs"); scheduled for Thu 2026-11-26 20:30 with a cover made from the 5.05 s frame (renders/cover-3x4.png).
Same script, voice and timing as the manga version. 14 boards: 12 new line drawings (Buzzy, Nano Banana 2, 3:4, 2K, no retries) + the demo's Agent drawing and hand; the last board is a text list drawn by code. `build.py` finds each drawing's box, times it on the spoken words, uses a right hand for the right column and a mirrored hand for the left, and builds captions from `words.json`. Check passed (only short-caption "line_unread" warnings, captions follow the voice); qa: 84.9 s, peak -1.5 dB, no long silences. Render: renders/2026-11-25-ai-words-handdraw_2026-11-25_13-10-38.mp4; upload copy renders/ai-words-handdraw-xhs.mp4.
What to improve next time: ask for exactly the grid wanted; 3 of 12 pictures came back with an extra row (left unused). Short on-picture labels are new text: show them to Michael.

## 2026-11-25 · agent-s2-ep1 (企业级 Agent 第 1 集: many users, one agent service)
Platform: YouTube (PUBLISHED 2026-11-25 about 18:58 SGT, public) + xhs (scheduled Fri 2026-11-27 12:30) · Length: 620.5 s (10:20) · 16:9 · Folder: videos/2026-11-25-agent-s2-ep1 · Style: H · article deep-dive, series 2 dark console look
Source: our own code (public repo build-an-enterprise-class-agent, ep01/, commit dd5d6b2), 25 real DeepSeek flash runs (ep01/demo), Claude Code docs (Hosting the Agent SDK, Authentication) in series/S2-EP1-RESEARCH.md.
Script: series/S2-EP1-SCRIPT.md (40 slides; outline, script and cards approved 2026-11-25 after Michael asked for a system architecture chapter). Voice: eleven chapter takes, all first try, pace 0.92. YouTube: https://youtu.be/W-82Pjn7EEI
What to improve next time: show the whole system architecture before the failure (now in the article-explainer skill); the first render had empty slides for up to 14 s before their first item (fixed in build.py: what appears first on a slide appears with its first words; copy that into the next episode, and check pictures taken 1 s after each slide starts, not only at the end); the script review caught sentences that claimed more than the traces showed; check every summary sentence against the saved runs (one wrong claim about the file tool reached a report); 10:20 was over the 8 to 9 minute target.

## 2026-11-28 — 定好的规则，Agent 改掉了 (从零做企业级 Agent 第 2 集)
Style: H · article deep-dive (series 2 navy and cyan) · Platform: Xiaohongshu (posted by Michael, 28 Nov 20:50) + YouTube (uploaded 29 Nov, 720p copy, https://youtu.be/ooUiiyRHx6w) · Length: 20:50 · 76 slides
Folder: videos/2026-11-28-agent-s2-ep2 · Source: our code and runs (build-an-enterprise-class-agent ep02/) and the Claude Code docs on permissions and managed settings
Chapters: 开场, 问题, 概念, 系统架构, 官方文档, 代码, 怎么测, 结果, 一个坑, 还没挡住, 结尾
Render: renders/2026-11-28-agent-s2-ep2_2026-11-28_11-44-43.mp4 (72.7 MB; 9.9 MB 720p copy: renders/agent-s2-ep2-upload.mp4)
What to improve next time: explain every concept with examples and real demos from the first outline (asked after the 39-slide script was approved); over 15 minutes needs a verified YouTube channel and a very small browser upload copy, so plan who uploads.

## 2026-11-29 · ai-evolution (AI 是怎么走到今天的 · 五个阶段)
Platform: xhs (APPROVED; published 2026-11-29 11:58 SGT) · Length: 156.6 s (2:37) · 9:16 · Folder: videos/2026-11-29-ai-evolution · Style: A · market news, adapted as "AI 数据笔记" with a five-phase bar on top
Script: SCRIPT.md v4 (approved by Michael; five phases, each a famous event plus a checked number; no country comparisons at his request; spoken lines passed the humanizer). Sources: Epoch AI Trends and blog, Stanford AI Index 2025 and 2026.
Voice: one HeyGen take, first try, pace 0.92. Music: HeyGen catalog track 0686a3cf (documentary explainer) at 0.11, looped; 8 bundled sound effects (pop, 5 whooshes on the phases, sparkle on the recap, ping on the question). Mix in assets/mix.wav.
Render: renders/2026-11-29-ai-evolution_2026-11-29_11-47-04.mp4 · qa: 156.57 s, peak -1.9 dB, no long silences.
Chart beats are timed with a W("phrase") helper over AT (Chinese words come one character each), so no times are copied.
What to improve next time: never start a GSAP scale tween from CSS `scaleX(0) rotate(..)`: the matrix can't be decomposed and the element blows up to a huge invisible size (the strike-through lines vanished until the CSS start became `rotate(..) scaleX(0.001)`; the nvda-huang-market "not gossip" strike has the same CSS). The hyperframes media-use bgm path needs the heygen CLI; the heygen MCP search_audio_sounds works without it.

## 2026-11-29 · ai-usage (差不多一半的 AI 消息，只是在问问题)
Platform: xhs (APPROVED; published 2026-11-29 about 20:13 SGT) · Length: 210.0 s (3:30) · 9:16 · Folder: videos/2026-11-29-ai-usage · Style: G · App-UI tutorial (一图看懂), six-tab chapter bar
Script: SCRIPT.md v3 (approved by Michael 2026-11-29; adds the AI agent chapter with Meta's Muse and its Singapore launch). Cards approved from preview contact sheets before the voice. Sources: OpenAI/Harvard/Duke NBER w34255 (2025), Anthropic Economic Index Jan and Mar 2026, Meta news posts 2026-09-08 and 2026-10-27, TechCrunch 2026-09-08 (paraphrased).
Voice: one HeyGen take, first try, pace 0.92, karaoke + push. Music: HeyGen catalog track 85793269 (calm warm tutorial) at 0.11, looped; 9 bundled sound effects (pop, 6 whooshes on the chapters, sparkle on the cheat sheet, ping on the question). Mix in assets/mix.wav.
Render: renders/2026-11-29-ai-usage_2026-11-29_19-59-18.mp4 · qa: 210.0 s, peak -1.0 dB, no long silences.
What to improve next time: cards were previewed with a fake take (0.24 s per character) that guessed 4:35; the real read was 3:30, so plan about 0.2 s per Chinese character at pace 0.92. sync.py used a stale `say` value and karaoke-wrapped captions that have data-say (fixed, plugin 0.5.2). 39 line_unread warnings were left as they are: they are voice-paced captions and items that pop in on their spoken word.

## 2026-11-29 · muse-intro (忘了退订的会员，这个 AI 能替你办吗？ · Meta Muse 介绍)
Platform: xhs (APPROVED by Michael 2026-11-29) · Length: 107.9 s (1:48) · 9:16 · Folder: videos/2026-11-29-muse-intro · Style: C · bold type, styled after 小西设计所's product covers (pastel gradient per scene, glossy icon tiles)
Script: SCRIPT.md v2 (approved by Michael 2026-11-29; line 18 changed to 「下面是流程示意，非实测。」): hook on forgotten subscriptions, Agent explained, OpenClaw contrast, three-layer architecture (你 · Muse 云端电脑 · Sentinel), a 流程示意 demo of cancelling subscriptions, chart and Singapore, the Amazon block and the Reuters report with Meta's reply, opinion, question. Sources in RESEARCH.md (Meta 9/8 and SG 10/27, TechCrunch, CNBC 9/21 and 9/27, Fortune 11/21, Built In, DataCamp, MindStudio).
Cards approved from preview contact sheets before the voice (built with build/build_muse.py and a placeholder take in .voice-fake).
Voice: one HeyGen take, first try, pace 0.92. HeyGen squeezed "叫 Sentinel / Meta 说" (41–43 s); fixed by hand from the audio loudness in words.aligned.json (copy in words.aligned.fixed.json). Music: HeyGen catalog track fd9688e1 (light upbeat tech-creative) at 0.11, looped; 7 bundled sound effects (pop, 2 whooshes on the architecture and demo, whoosh-short on the chart, glitch on the news, sparkle on the opinion, ping on the question). Mix in assets/mix.wav.
Render: renders/2026-11-29-muse-intro_2026-11-29_21-35-47.mp4 · qa: 107.87 s, peak -1.1 dB, no long silences.
What to improve next time: a template .html with data-composition-id in the video folder counts as a second root composition (check error); keep builder files in build/. Placeholder timing at 0.2 s per character guessed 114 s; the real read was 108 s.

## 2026-11-29 · agent-website (我没写一行代码，AI Agent 半小时做出新加坡旅游网站)
Platform: xhs (SCHEDULED for 2026-12-01 12:30 SGT) · Length: 109.9 s (1:50) · 9:16 · Folder: videos/2026-11-29-agent-website · Style: B · screen tutorial (warm paper, six-chapter bar, real phone + desktop recordings of the live site captured with Puppeteer at 3x, Michael's two chat screenshots zoomed, his verbatim prompts as 我发的 bubbles, drawn GitHub Pages and timeline cards)
Script: 24 lines, "Full story" version approved by Michael (script.json): 结果 → 我怎么说 → 它怎么做 → 为什么用 GitHub → 花了多久 (21:49→22:05 ≈16 分钟, 22:09→22:15 6 分钟, 不到半小时, from the session's timestamps) → 三件事 (说目标，答问题，想加东西就再说一句) → 你最想让它做个什么网站？
What to improve next time: ask for chat screenshots before the storyboard (Michael had only two; scenes without one show only his own prompts, never agent messages); Chrome's screencast sends no frames while the page is still, so record.mjs must hold the last frame until stop; videos inside a timed #stage are a lint error, keep the stage untimed; the first script was approved at 70 s and then rewritten to 2 min when Michael added three asks, so ask "anything else to cover?" before approving a script.

## 2026-11-30 — 20种攻击，打Agent权限规则 (从零做企业级 Agent 第 3 集)
Platform: xhs (published 2026-12-01 23:41 SGT) + YouTube https://youtu.be/40Sa2Lb7-Lg (public 2026-12-01) · Length: 19:40 · 16:9 · Folder: videos/2026-11-29-agent-s2-ep3 · Style: series 2 dark console (preset H structure)
Script: 90 slides, approved by Michael (script.approved.json): 问题 → 概念 → 架构 → 官方文档 → 代码和测法 → 二十种攻击 → 一个坑 → 真实模型 (105 runs) → 还没挡住什么 → 结尾
Texts: x-assistant/xhs-s2-ep3-post.md, yt-s2-ep3-post.md
Render: renders/2026-11-29-agent-s2-ep3_2026-11-30_19-56-48.mp4 (66.9 MB; cover renders/cover.png) · qa: 1179.60 s, peak -1.5 dB, longest pause 1.6 s.
What to improve next time: judge real runs from the saved conversation, not the service reply cut at 500 characters (the first set of real runs had to be thrown away).

## 2026-12-02 — 巴菲特去世：他留下的四课 (tribute)
Platform: xhs (published 2026-12-02, "post it") · Length: 2:27 · 9:16 · Folder: videos/2026-12-02-buffett · Style: tribute (black and gold, serif, no photos)
Script: 25 lines, approved by Michael ("Ok"): life, Berkshire, four lessons (时间, 看得懂, 简单, 回馈社会). First short version (50 s, 9 lines) kept in v1-short/ (Michael asked for more about him and for 回馈社会/捐赠 wording).
Sources: CNBC, ABC (Wikipedia only where they agree). Conflicts left out: house year, first-stock sale.
Voice: one HeyGen take, first try, pace 0.92. Render: renders/2026-12-02-buffett_2026-12-02_09-45-27.mp4 (12.6 MB; upload copy 2.0 MB)
What to improve next time: data-say must cover every spoken word between captions or sync.py stops; .cap needs visibility:hidden in CSS, not opacity:0 (sync toggles visibility).

## 2026-12-03 — 我们给 Agent 加了沙盒：26 种攻击挡住几种 (series 2, ep 4)
Platform: xhs + YouTube (published 2026-12-03, Michael: "both") · Length: 14:49 · 16:9 · Folder: videos/2026-12-03-agent-s2-ep4 · Style: H · article deep-dive (series 2 console look)
Source: our own code and 26-attack test (ep04), plus official sandbox docs (avatar-video/series/S2-EP4-RESEARCH.md). 72 slides, 11 chapters.
Voice: one HeyGen take per chapter, pace 0.92; ch6 failed twice (likely usage limit) and was redone by resuming run_takes.py. Render: renders/2026-12-03-agent-s2-ep4_2026-12-03_09-35-07.mp4 (50.8 MB; upload copy 9.6 MB at crf 38, mono 40k audio, to fit the 10 MB Chrome limit). YouTube: https://youtu.be/t20R_wEbNR4
What to improve next time: a 15-min video needs crf 38 to fit 10 MB, so the upload copy looks soft; ask for a direct file route for long videos. The outline said "16 changes" for the switch-off check; final is 17.

## 2026-12-03 — 从零做企业级 Agent S2 第 5 集：一把引擎看不到的密钥
Style: H · article deep-dive · Platform: YouTube (public, https://youtu.be/q7lU0XIdEOM); XHS public (3 Dec) · Length: 12:10 · Folder: videos/2026-12-03-agent-s2-ep5
Source: our own ep05 code and tests (key proxy, 10 attacks 8 vs 0, 13 switch-offs, 10 real DeepSeek runs) + Anthropic secure-deployment docs
Chapters: 开场 · 问题 · 概念 · 系统架构 · 官方文档 · 代码和测法 · 10 种攻击 · 坑 · 代价 · 真实模型 · 还没挡住 · 结尾
What to improve next time: check the XHS domain resolves before the render; 12 min is long, consider splitting.

## 2026-12-04 — 从零做企业级 Agent S2 第 6 集：两家公司，一个进程
Style: H · article deep-dive (series 2 console look) · Platform: YouTube public https://youtu.be/7YBK6Cv2ea0; XHS public (审核中) · Length: 13:32 · Folder: videos/2026-12-04-agent-s2-ep6
Source: our own ep06 code, 16-attack test (3 vs 0), 15 real DeepSeek runs, official docs (series/S2-EP6-RESEARCH.md). 55 slides, 12 chapters.
Render: 45 MB; upload copy 9.1 MB needs crf 32 + mono 40k audio (64k stereo audio alone was 6.5 MB).
What to improve next time: read the previous episode's playlist and thumbnail from posts.md before filling the YouTube form (this time the playlist was wrong and was fixed after publishing); start the render with a foreground run_in_background command (a nested & render is cancelled when its shell exits).

## 2026-12-06 · 狮熊账本 App intro (XHS, product-intro preset J) · v4 APPROVED, published on XHS 6 Dec
- Folder `videos/2026-12-06-lion-panda-intro/`; render `renders/2026-12-06-lion-panda-intro_2026-12-06_17-05-38.mp4` (2:28, 28.5 MB).
- Story (Michael's idea): result first — real Android emulator screen recording as the hook (`assets/hook.mp4`, inserted by `post.py`), 0 行代码 twist, features on iPhone + Android, "大多数人直接让 AI 写代码，我没有", steps 0–4 (tools, H5 prototype + before/after slider, build, test bugs, stores), the open-source mobile-app skill and how to install it, ending 你学会自己做一个想要的 App 了吗？
- One HeyGen take (free model) at pace 0.92; music fd9688e1 at 0.11 + 11 effects. Earlier chronological script kept in `v3-chronological/`.
- heygen_take.sh's nested `claude -p` couldn't save the files (permission prompts); saved by hand from its tool-result JSON.

## 2026-12-06 · 微波炉 science animation — first preset K video (科普动画) · 16:9 · sample approved, full v1 waiting for review
- Folder `videos/2026-12-06-microwave-sample/`; sample render `renders/2026-12-06-microwave-sample_2026-12-06_21-52-23.mp4` (0:29, scenes 0–2 of 11, no voice, music bbafd3cf at 0.7 + 2 effects).
- New preset K, learned from 许先森Ai (`brand/SCIENCE-ANIMATION-PLAYBOOK.md`); builder `voice-video/scripts/science_anim.py`, how-to `voice-video/references/science-anim.md`.
- Fixed before showing: oven too small and off-centre, no hook on frame 0, zoom turned the frame white, charges too small, 28 radial gradients (black-frame risk), subtitles shown too briefly.
- Full v1: `renders/2026-12-06-microwave-sample_2026-12-06_22-01-11.mp4` (1:58, 33 MB, 11 scenes, 57 subtitles, peak −1.0 dB, no black frames). Fixed before showing: molecule ids `f4`/`f9` clashed with the tag ids (rotated the 49亿 tag), thermometer and patent card overlaps, three subtitles/tags shown too briefly.

## 2026-12-06 · 微波炉 v2 — rebuilt as a chase, with Michael's voice (preset K) · 16:9 · v2 APPROVED, published on XHS 7 Dec
- Folder `videos/2026-12-06-microwave-v2/` (v1 stays in `2026-12-06-microwave-sample/`). Preview without voice: `renders/microwave-v2-preview-no-voice.mp4` (2:23 placeholder timing).
- Why: Michael found v1 weaker than 许先森's fibre video in music rhythm, beats and storytelling (measured in `brand/SCIENCE-ANIMATION-PLAYBOOK.md`, second pass).
- Changes: script rewritten as one journey with 可… obstacles, a compass analogy, 倒回去 and —— cliffhangers, an emotional ending; voice on; camera flies scene to scene ("fly": true); music stitched from 3 catalog tracks (driving → calm under the history → building finale) and ducked under the voice; 5 bass hits on the reveals; pops snapped to the beat with B().
- Tooling added: science_anim.py `fly`, `B()`, `〔shown|spoken〕`, duplicate-id check; product_intro_mix.py `music` plan, `hits`, sidechain ducking, beats.json.
- Voiced: one HeyGen take (free model, 98 s) at pace 0.92 + 12 holds (+10.8 s) → `renders/2026-12-06-microwave-v2_2026-12-06_23-02-05.mp4` (1:58, peak −1.1 dB, no black frames, no gaps). Music 7.5 dB under the voice in pauses; hits turned down to 0.3 after they peaked 10 dB over the voice. Fixed: heat-scene molecule ids `w*` clashed with wave paths `#w2`/`#w7`.

## 2026-12-08 — 新加坡找工作，10 个网站 (APPROVED, published on XHS 2026-12-08)
Platform: xhs · Length: 84.1 s · 9:16 · Folder: videos/2026-12-08-sg-job-sites (build.py writes script.json + index.html) · Render: renders/sg-jobs.mp4 (9.8 MB)
Source: WeChat article by 新加坡狮城椰子 (2026-12-07) as a lead, each site opened on its own domain; MOM pass rules; SPF mid-year 2026 scam brief. Dropped unverified claims (Indeed MRT search, year-on-year vacancy drop); FreelanceZone showed 16 jobs and the article's /fz-jobs link was dead.
Voice: one HeyGen take, pace 0.92. LinkedIn screenshot had the Google sign-in box with Michael's email: removed from the page before the shot used.

## 2026-12-08 — 从零做企业级 Agent 第 7 集：审计日志
Style: H · article deep-dive (series 2 dark console) · Platform: YouTube (https://youtu.be/UzZ9zwvulD0) + 小红书 · Length: 9:36 · Folder: videos/2026-12-08-agent-s2-ep7
Source: our own ep07 code and runs; Claude Code monitoring docs
What to improve next time: check polyphonic characters (行 háng) before the take; a homophone in script.json with the right caption fixes one chapter cheaply.

## 2026-12-08 — 个人主页教程：为什么做、怎么做、personal-site skill (v2, APPROVED, published on XHS 2026-12-08)
Style: J · product intro · Platform: xhs · Length: 2:36 (156.5 s) · 9:16 · Folder: videos/2026-12-08-personal-site · Render: renders/2026-12-08-personal-site_2026-12-08_21-26-27.mp4 (30.7 MB)
v1 → v2 (Michael's notes): the live site plays full screen (record_hook.mjs hook|tour, 1080×1920 screen recordings) instead of a small phone frame; dropped the "0 lines of code / 15 minutes" angle; added why (scattered platforms → one link → it's yours, free on GitHub Pages) and a card on what the personal-site skill does.
Voice: one HeyGen take, pace 0.92. Music fd9688e1 at 0.11 (copied from the lion-panda folder) + 10 effects. Site clips re-timed to the real word times. QA: peak −1.0 dB, no gaps. v1 screenshot: the guessed Chinese name is covered.

## 2026-12-08 — short-drama skill intro：一个想法，变成一部 AI 短剧 (v1, APPROVED, scheduled on XHS for 12:30 9 Dec)
Style: J · product intro · Platform: xhs · Length: 2:35 (155.4 s) · 9:16 · Folder: videos/2026-12-08-short-drama-skill
The product is the drama itself, so real 《凌晨三点的K线》 EP5–EP6 footage plays full screen on the hook and the step-6 edit tour (make_clips.sh cuts it, re-timed to the real words); cards use the real character sheet, EP6/EP7 keyframes and the EP6 review contact sheet. Story: the problem (faces, wrong speaker, burned-in subtitles, voices) → six steps → open source + 22 failure modes → install (playlet@claude-agents) → what to prepare (Buzzy, HeyGen; EP7 ran out of credits) → question.
Render: renders/2026-12-08-short-drama-skill_2026-12-08_22-11-35.mp4 (35 MB). Voice: one HeyGen take, pace 0.92. The nested take session retyped words.json; replaced with HeyGen's original array from its tool-result file (identical, 642 words). Music fd9688e1 at 0.11 (copied from personal-site) + 12 effects.

## 2026-12-09 · science-explainer skill intro (XHS, product-intro preset J) · 9:16 · v1 APPROVED, published on XHS 9 Dec
- Folder `videos/2026-12-09-science-skill-intro/`; preview without voice `renders/skill-intro-preview-no-voice.mp4` (1:38 placeholder timing, music fd9688e1).
- Angle: the 微波炉 video used no video model; 4 steps (research + chase script, pictures as code, cloned voice timed per character, HyperFrames frame-by-frame render), what Michael does (approve, publish), how to use the skill (clone, npm install, clone your voice in HeyGen, /science-explainer <topic>).
- Hook: a 9.6 s montage of the 微波炉 video in a card (`post.py`), frames from it on the code and render cards.
- Fixed before showing: scene-4 ids c1–c4 clashed with the caption ids (the captions' timing hid them); scene 4 overflowed the stage.
- Voiced: one HeyGen take (free model, 85.5 s) at pace 0.92 → `renders/2026-12-09-science-skill-intro_2026-12-09_22-41-16.mp4` (1:33, peak −1.0 dB, no gaps). Music fd9688e1 at 0.11 + 10 effects. The take came back inline, so its words were saved by hand to `.voice-heygen-full/words.json`.

## 2026-12-09 · 多模态模型 science animation (preset K) · 16:9 · v2 voiced; XHS note scheduled 20:30 Thu 2026-12-10
- Folder `videos/2026-12-09-multimodal/`; Michael's topic. v1 (photo journey + history 2014→2026) rejected: Michael wants no history, only 多模态 vs 单模态 explained clearly.
- v2: hook 拍冰箱照片问 AI 今晚吃什么 → 它没有眼睛，怎么看懂的？ → text-only AI sees nothing → 单模态 = one sense each, can't understand each other → passing notes loses details (几个？熟没熟？还剩多少？) → 多模态 = one brain → photo cut into tiles = words, your sentence too, one row → shared map → comparison table → back to the fridge (只剩半盒) → 你饿了.
- Preview without voice `renders/multimodal-preview-no-voice.mp4` (2:47 placeholder timing). Music 65afc942 → 2eff3687 → 85c6cfc2. Sources in RESEARCH.md.
- 2026-12-10: script v2 approved; one HeyGen take (free model, 109.4 s) slowed to 0.92, holds +9.5 s → final `renders/multimodal-v2.mp4`, 2:09, peak −1.1 dB, no gaps. Music raised to 0.60 (pauses −25.8 dB vs speech −18.4; hits −13.4). Cover flash fixed so frame 0 shows the photo clearly.

## 2026-12-10 — 新加坡 AI 岗位月薪多少？7 个岗位从低到高 (v1, replaced by v2 below)
Platform: xhs · Length: 88.0 s · 9:16 · Folder: videos/2026-12-10-sg-ai-salaries (build.py writes script.json + index.html + review/review.html) · Render: renders/2026-12-10-sg-ai-salaries_2026-12-10_08-24-43.mp4 (24.7 MB)
Why: follow-up to the 6,230-view job-sites video (same cream/navy/red look, list format, no music). Topic picked by Michael from suggestions (#2).
Source: MOM Occupational Wages June 2025 via data.gov.sg d_9917e751f7498502f70052a940a3f312 (gross monthly, full-time residents, excl. bonus; P25/median/P75); NodeFlair 2026 Tech Salary Report via Vulcan Post 4 May 2026 (software engineer medians with vs without AI: +25% junior, +13% mid, +18% senior; article is sponsored).
Cards approved from headless-Chrome stills (review/sheet1-2.jpg) before the voice. Voice: one HeyGen take (free model, 80.3 s raw), pace 0.92, sync.py --push. HeyGen's words wrote 两百 as 二百: script changed to match, no new take.
QA: peak −1.5 dB, one 0.7 s+ pause inside the closing question (natural).

## 2026-12-10 · 看懂AI 第1集：大模型, office version (option A) · 9:16 · silent preview, waiting for review
- Folder videos/2026-12-10-llm-office: cream dotted-paper office, robot new employee, chapter bar, white caption stickers (theme.css, gen_office.py). Builder now takes "size", "theme" and "chapter" in anim.json.
- Real demo in sc4: claude -p asked 今晚吃什么 three times (all 番茄炒蛋, different wording), logged in RESEARCH.md.
- Short (option B): videos/2026-12-10-llm-short, 一句话讲清 大模型, ~15 s with voice.
- Music (Michael chose track A, 2026-12-10): HeyGen 7fd3056c ukulele, looped gap-free as assets/music/ukulele-loop.wav (4:50), one track at vol 0.7 of the plan level; cartoon effects (pop, whoosh-short, typing, chime, sparkle) replace the cinematic hits. Sound research in brand/AI-EXPLAINER-RESEARCH.md.
- Chosen by Michael 2026-12-10 ("Option A + B") after the style research in brand/AI-EXPLAINER-RESEARCH.md; the 16:9 space version below is replaced.

## 2026-12-10 · 看懂AI 第1集：大模型 (preset K, new beginner series) · 16:9 · superseded by the office version
Folder: videos/2026-12-10-llm-next-word · Series plan (from XHS topic views, 10 Dec): 大模型 → token → 机器学习/训练 → 提示词 → AI幻觉 → RAG → 智能体 → AI画图 → 多模态 (done) → 具身智能.
Story: 床前明月光 → 疑是地上霜 typed out one character at a time; the phone keyboard also guesses; slowed down, every next character gets a score; one character = one loop; not a database (ask twice, two answers); it read enough text to take a person tens of thousands of years; Q→A in web text + extra training; 参数 as knobs, GPT-3 1750亿; Shannon 1951 letter guessing; 像 ≠ 真 (hallucination teaser); dictionary 查 vs model 猜; back to the poem, next episode: token. 12 scenes, 616 characters. Music: same three catalog tracks as 多模态. Preview: renders/llm-next-word-preview-no-voice.mp4 (placeholder timing, 3:16; the real voice will be about 2:30).

## 2026-12-10 — 新加坡 AI 岗位月薪 v2: job-board data, AI roles only (waiting for Michael's listen)
Why: Michael found v1 "more like IT, not AI" and asked for exact salary data from job sites. v1 kept in v1-mom/.
Source: MyCareersFuture public job API, 29 AI search terms → 2,596 open postings → 758 with an AI word in the title and a monthly range, reposts removed (posted 2026-11-10 to 12-10). Pay = median of range midpoints. Scripts + data + SUMMARY.md in data/.
Roles: intern 1,330 · research 7,000 · AI/ML eng 8,300 · MLOps 9,500 · LLM/GenAI 10,000 · architect/solutions 10,000 · head/director 12,250. Extra card: TikTok+ByteDance 16,875 (63) vs universities/A*STAR 6,150 (43).
Length 89.3 s · Render: renders/2026-12-10-sg-ai-salaries_2026-12-10_08-47-28.mp4 (25.1 MB). One HeyGen take, pace 0.92, sync.py --push. Avoided 两 in the script (HeyGen writes it as 二).
QA: check passed after fixing a source-line/caption overlap on the big-tech card; peak −1.5 dB; no gaps.

## 2026-12-11 — 新加坡软件测试 / QA 岗位月薪 v1 (waiting for Michael's listen)
Platform: xhs · Length: 82.8 s · 9:16 · Folder: videos/2026-12-11-sg-qa-jobs (build.py writes script.json + index.html + review/) · Render: renders/2026-12-11-sg-qa-jobs_2026-12-11_22-22-37.mp4 (21.0 MB)
Why: Michael asked for an XHS video on the QA/test job-market report, "refer my current xhs version" -> same look and method as 新加坡 AI 岗位月薪 v2.
Source: MyCareersFuture public API, 19 QA/test terms -> 722 postings -> 114 software QA/test postings with monthly pay (posted 2026-11-11 to 12-11), reposts, interns, part-time and non-software QA removed. Pay = median of range midpoints. data/SUMMARY.md, fetch_qa.py, analyze_qa.py, strict.py.
Levels: QA/test engineer 5,250 (67) · senior 7,250 (40; 5+ yrs asked 7,500) · lead/manager 8,500 (only 7). Automation title 6,625 (24) vs others 5,950. Skills: automation 55, Selenium 34, performance 21, API 17.
Script and 10 cards approved by Michael before the voice. One HeyGen take (75.8 s raw), pace 0.92, sync.py --push. QA: peak -1.5 dB, one natural pause in the closing question; line_unread warnings on last two captions only.
What to improve next time: the broad title filter let non-software QA in; the strict software filter was added afterwards, so build it into analyze from the start.

## 2026-12-11 — 新加坡软件测试 / QA 岗位月薪 v2 (168 postings, + SDET and AI evaluation; waiting for Michael's listen)
Why: Michael asked whether test developer and AI evaluation roles were included; v1 searched only 19 terms (114 postings). Added 24 terms -> 168 postings. v1 kept in v1-114/ (script, timing, voice, build_v1.py); v1 render replaced.
Numbers: QA/test 5,000 (102) · senior 7,000 (51) · lead/manager 9,000 (15; 13 ask 5+ yrs) · automation title 6,625 (26) vs others 5,653 (+17%) · SDET 6,950 (6) · AI evaluation 10,500 (5, max 17,000) vs AI voice manual testers 4,500 (10). data/SUMMARY.md, analyze_v2.py.
Length 85.5 s · Render: renders/2026-12-11-sg-qa-jobs_2026-12-11_23-14-29.mp4 (one HeyGen take, pace 0.92). QA: peak -1.5 dB, no gaps. Script and cards approved by Michael before the voice.
Caught on review: the automation card said 24 postings but the data said 26 (hard-coded count). What to improve next time: take card counts from the analysis output, not typed by hand.

## 2026-12-11 — 新加坡软件测试 / QA 岗位月薪 v3 (new ending; waiting for Michael's listen)
Change: Michael confirmed in chat ("确认该结尾") the closing question: 你最近在关注测试相关的岗位嘛？你的理想薪资是多少？ (end card: 你的理想薪资是多少？). Whole voice re-taken (one take, pace 0.92); v2 kept in v2-ending/.
Length 90.2 s · Render: renders/2026-12-11-sg-qa-jobs_2026-12-11_23-44-58.mp4 · QA: peak -1.5 dB; one pause >0.7 s at 64.9 s after "AI 评测。" (sentence break).
Final report with JobStreet / LinkedIn / Indeed / Glints findings: videos/2026-12-11-sg-qa-jobs/REPORT.md (Indeed blocked by Cloudflare check, not bypassed).
Note: the channel message asking for this ending change first arrived flagged as not from the user; asked Michael to confirm before acting, he did.
v3 APPROVED and published on XHS 2026-12-12 (Michael: "Ok publish now").

## 2026-12-12 — 新加坡AI产品经理月薪，扒了238个岗位
Platform: xhs (also YouTube Short, X) · Length: 88.9 s · Folder: videos/2026-12-12-sg-pm-jobs
Script: 11 sentences (data/SUMMARY.md, script.json); closing question "你最近在关注产品经理的岗位嘛？你的理想薪资是多少？"
Same style as the QA/AI salaries videos (cream/navy/red cards, one HeyGen take at pace 0.92). Approved by Michael 2026-12-12.
What to improve next time: a "高出 22%" style claim must say what it is compared with (non-AI, not the overall median); build.py with a literal "%" inside a % format string needs "%%".

## 2026-12-12 — 新加坡算法工程师月薪，扒了341个岗位
Platform: xhs, youtube, x · Length: 112 s · Folder: videos/2026-12-12-sg-algo-jobs
Script: 11 sentences; 341 algorithm/AI postings on MyCareersFuture, algorithm-title median S$11,750, AI-direction +35% (+15% without ByteDance)
What to improve next time: ByteDance ranges skew the algorithm numbers; say so on the card, and watch the lone-character wraps in the hook title.

## 2026-12-12 — 从零做企业级 Agent 第 9 集：发布门槛｜改一行，怎么知道能不能发
Platform: xhs, youtube · Length: 9 min 51 s · Folder: videos/2026-12-12-agent-s2-ep9
Script: 49 slides, 12 chapters (release gate: pass^k, 150 real runs on DeepSeek flash, GitHub CI red/green proof); approved by Michael 2026-12-12 (script + cards, then voice + texts)
What to improve next time: HeyGen joins "k：k" and GITHUB_TOKEN into one word, so beat phrases must use words that are spoken separately; make the placeholder timing (preview) before building so the first review already has beats checked at runtime.

## 2026-12-13 — 新加坡 AI 岗位工资排名 + AI Infra 还是 AI 应用
Platform: xhs (scheduled 14 Dec 12:30), YouTube https://youtu.be/Oaja6tCtFB0, X (link post) · Length: 210 s · Folder: videos/2026-12-13-sg-ai-infra-vs-applied
Script: 25 sentences, one HeyGen take at pace 0.92; 747 AI roles on MyCareersFuture (2026-11-13 to 12-13), 9-role salary ranking coloured by track, company gap, Infra vs 应用 (pay S$9,500 vs S$8,500, barrier, competition, skills, +27% / +13% vs traditional roles). Data and full report: research/sg-ai-jobs-2026-12/REPORT.md
Render: videos/2026-12-13-sg-ai-infra-vs-applied/renders/2026-12-13-sg-ai-infra-vs-applied_2026-12-13_17-18-56.mp4 · Script and cards approved by Michael 2026-12-13; APPROVED 2026-12-13
What to improve next time: check every sub-role's title list before quoting it ("HPC" matched home-and-personal-care jobs and moved the Infra median from S$8,875 to S$9,500).

## 2026-12-14 — GPT-6.3 Astra: why it is hot + user demos
Platform: not posted yet (waiting for Michael's approval) · Length: 56 s · 9:16 · Folder: videos/2026-12-14-gpt63-astra (build.py writes script.json + index.html + review/)
Render: renders/2026-12-14-gpt63-astra_2026-12-14_09-56-37.mp4 (40 MB). Dark navy + cyan cards. Scenes 4-5 use real screen recordings of public playable demos (Black Rain by TokenGremlin, Paris Metro simulator by Thomas Ricouard), recorded with rec_game.mjs. Michael removed the 6.2 lines and the caveat line; ending question: "AGI 的时代，真的来了吗？"
Facts: RESEARCH.md. All user demo numbers are self-reported.
What to improve next time: the "caveat" line was cut by Michael, so the yellow 作者自述 tags are the only honesty marker; test whether demo pages load in headless Chrome before promising footage.
Posted 2026-12-14: YouTube Short https://youtube.com/shorts/nkReSLsl_So, Xiaohongshu note (now), X https://x.com/michaelyang0827/status/2132323841372471529. APPROVED by Michael.

## 2026-12-14 — 新加坡 FDE 岗位：月薪、谁在招、要什么技能
Platform: YouTube Short, XHS, X (all 2026-12-14) · Length: 88 s · 9:16 · Folder: videos/2026-12-14-sg-fde-jobs (build.py writes script.json + index.html + review/)
Render: renders/2026-12-14-sg-fde-jobs_2026-12-14_13-16-26.mp4. Cream look from the SG QA video. Data: MyCareersFuture API (26 FDE-titled postings, median S$10,500), LinkedIn 99+, JobStreet 28+ (Cloudflare blocked page 2), Glints none; see RESEARCH.md. Michael removed the caveat line.
What to improve next time: write the caveat into the post text even when cut from the video; say JobStreet count is a floor.

## 2026-12-14 — 工程解读 03：Agent 上线流程（Anthropic 驻场工程师的 5 阶段 13 步）
Style: H · article deep-dive · Platform: YouTube (https://youtu.be/nsr7NqC4Bog), Xiaohongshu · Length: 10:59 · Folder: videos/2026-12-14-anthropic-fde-agents
Source: "How Anthropic's engineers turn ideas into AI agents" (Abby Sticha, 2026-12-07), https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents
Chapters: 开场 · 先问 · 准备 · 设计 · 平台和验收 · 评测集 · 爬山 · 生产和影子模式 · 上线和维护 · 合起来 · 结尾 (43 slides, 6 redrawn architecture charts marked 示意)
Render: renders/2026-12-14-anthropic-fde-agents_2026-12-14_17-50-21.mp4
What to improve next time: spoken acronyms ("S O P") come back from the voice as one word, so match phrases on the joined form; check phrase timing right after the real voice, not only with the preview.

## 2026-12-15 — 新加坡售前岗位月薪（解决方案工程师 / Pre-sales）
Platform: YouTube Short (https://youtube.com/shorts/3Eaqg0OC6AU), Xiaohongshu (scheduled 20:30), X · Length: 2:06 · Folder: videos/2026-12-15-sg-presales-jobs
Data: fresh MyCareersFuture pull on 15 Dec (data/analyze_fresh2.py): 107 pre-sales / solutions postings with monthly pay, median S$6,000; AI in title 13 postings S$11,000; saved 10 Dec AI-tagged set (75 postings, S$10,000) shown as a second layer.
Script: 11 slides (hook, what it does, years, level tags, title words, spread, AI, big names, skills, caveats, question); numbers in data/facts_fresh2.json.
What to improve next time: the government API timed out for hours on 15 Dec and then recovered, so retry later before falling back to saved data; the first cards were too small to read on a phone, so start with big text and send cards two per image; check captions against the real voice right after build_vo (three phrases differed from what was spoken).

## 2026-12-15 — 从零做企业级 Agent 第 10 集：失败处理
Style: H · article deep-dive (own code, real kill test) · Platform: YouTube + Xiaohongshu · Length: 8:14 · Folder: videos/2026-12-15-agent-s2-ep10
Source: own code and runs (ep10/ in build-an-enterprise-class-agent); docs: Claude Code Errors (Automatic retries), Agent SDK hosting. Chapters: 开场, 问题, 概念, 系统架构, 官方文档, 代码和测法, 假模型检查, 真实模型, 坑, 还没做到, 结尾. YouTube https://youtu.be/vmc4x8lSEPQ; XHS scheduled 16 Dec 12:30.
What to improve next time: results showed no clear saving from resume (5 trials); a task whose progress lives only in the conversation would test it better.

## 2026-12-16 — OpenAI Skydive 产品介绍
Style: J · product intro + 5 full-screen clips screen-recorded from OpenAI's launch page (labelled 画面来源：OpenAI 官方演示) · Length: 2:32 · Folder: videos/2026-12-16-openai-skydive
Render: renders/2026-12-16-openai-skydive_2026-12-16_22-37-53.mp4; upload copy renders/skydive-xhs.mp4. APPROVED 2026-12-16; Xiaohongshu scheduled 17 Dec 20:30.
What to improve next time: look for official demo footage before the first cards go out. Vimeo embeds locked to openai.com can be screen-recorded from the real page; other windows can cover the capture, so check the frames for private content before cutting.

## 2026-12-16 — 工程解读 04：Skydive 原理｜AI 怎么实时操作电脑 (APPROVED)
- Style: H · article deep-dive, 16:9, 7:35, Michael's cloned voice (9 takes, one per chapter, pace 0.92)
- Folder: avatar-video/videos/2026-12-16-skydive-how/
- Source: OpenAI "Meet Skydive" https://openai.com/index/meet-skydive/ + GPT-6.1 Terra system card §10 + OpenAI Help Center
- Chapters: 用电脑 / 为什么慢 / 视频流 / 声音 / 安全 / 代价 / 合起来 / 结尾
- Render: renders/2026-12-16-skydive-how_2026-12-16_23-20-50.mp4
- Platforms: YouTube public https://youtu.be/YRPZQqmcmG0 ; Xiaohongshu scheduled Thu 17 Dec 12:30
- Note: the short Skydive intro of the same day overstates "move the mouse and you take over"; the help page says some actions may continue. This deep-dive states the precise version.

## 2026-12-17 — 工程解读 05：Skydive 逆向｜安装包里藏着什么，快在哪 (APPROVED)
- Style: H · article deep-dive, 16:9, 9:42, Michael's cloned voice (10 takes, one per chapter, pace 0.92)
- Folder: avatar-video/videos/2026-12-17-skydive-reverse/
- Source: 公众号深思圈 "逆向 Skydive 背后的技术实现" https://mp.weixin.qq.com/s/Ap17VdjKzntVR7wvY_ws9Q (community developer's static analysis) + OpenAI Meet Skydive / system card / help page
- Chapters: 信息来源 / 架构 / 一次点击 / 速度真相 / 鼠标与安全 / 代价 / 复刻与补充 / 合起来 / 结尾
- Render: renders/2026-12-17-skydive-reverse_2026-12-17_19-58-37.mp4; upload copy renders/skydive-reverse-up.mp4
- Platforms: YouTube public https://youtu.be/aoGkVj5eqQg ; Xiaohongshu scheduled Fri 18 Dec 20:30
- Note: every claim labelled article / OpenAI / author's estimate. The ch7 tab label still says 复刻与更正 while the slide says 补充 (cosmetic). Run the reviewer earlier next time: it found 8 must-fixes in the script.

## 2026-12-20 — 新加坡数据分析师月薪，扒了105个岗位（含 AI 部分）
Platform: xhs, youtube, x (xhs scheduled 21 Dec 20:30) · Length: 153 s · Folder: videos/2026-12-20-sg-da-jobs
Script and 15 cards approved by Michael ("looks not bad") before the voice. One HeyGen take (140.4 s raw), pace 0.92, sync.py --push. Render: renders/2026-12-20-sg-da-jobs_2026-12-20_21-05-31.mp4 (36.9 MB). QA: peak -1.5 dB, no silences.
Data: 105 data/BI/analytics postings, 42 titled Data Analyst, median S$6,375; 5+ yrs S$10,375 vs 0-2 yrs S$5,375; SQL tag +30%; AI part: 7 of 56 mention AI, median 5,250 vs 5,750 (data/SUMMARY.md). The AI-can-do and replace cards are opinion, labelled as such.
What to improve next time: build.py only adds the <audio> tag if assets/vo.wav exists, so re-run build.py (then sync.py) after build_vo; the first render had no audio. heygen_take.sh's nested claude -p could not run Bash to extract the take: I finished it from the tool-result JSON by hand (no second paid call).

## 2026-12-21 — 从零做企业级 Agent 第11集：人工审批 (APPROVED, "Ok" 21 Dec)
Platform: YouTube public 21 Dec (https://youtu.be/2NXTV025O0g), xhs scheduled 22 Dec 12:30 · Length: 576 s · Folder: videos/2026-12-18-agent-s2-ep11
Voice: 11 chapter takes (ch0-3, 5 recorded 18 Dec; ch4, 6-10 recorded 21 Dec after the HeyGen refill), takes.py merge, slow_take 0.92. ch7 and ch9 audio recovered from saved tool results (helper could not write files). Render: renders/2026-12-18-agent-s2-ep11_2026-12-21_13-41-19.mp4 (87 MB), review copy renders/ep11-send.mp4 (9.8 MB). QA: peak -1.4 dB, length OK.

## 2026-12-21 — 从零做企业级 Agent 第12集：部署 (APPROVED, "Okay" / "Yes both" 21 Dec)
Platform: YouTube public 21 Dec (https://youtu.be/g0nWG0HzOxQ), xhs scheduled 22 Dec 20:30 · Length: 601 s · Folder: videos/2026-12-21-agent-s2-ep12
Voice: 14 chapter takes (all recorded 21 Dec, 14 HeyGen calls, 593 credits before), takes.py merge, slow_take 0.92. Render: renders/2026-12-21-agent-s2-ep12_2026-12-21_21-13-06.mp4 (33.7 MB), upload copy renders/ep12-send.mp4 (8.6 MB, crf 34). QA: peak -1.5 dB, length OK.
Cards: 51 slides, script approved ("Ok" 2405) and cards approved ("Ok" 2416) before the voice. Cover fix: the 第12集 badge wrapped to two lines and the box emoji overlapped the title (nowrap + hide the emoji).
Not done: humanizer pass on the post texts, a video-reviewer run, a full watch of the render. Article, diagrams and README row for EP12 in the series repo; EP12 code (ep12/, ci.yml) not committed or pushed.

## 2026-12-22 — 从零做企业级 Agent 第13集：数据 (APPROVED, "OK" / "Ok" 22 Dec)
Platform: YouTube public 22 Dec (https://youtu.be/T3jYBhxnJqk), xhs scheduled 23 Dec 12:30 · Length: 711 s · Folder: videos/2026-12-21-agent-s2-ep13
Voice: 16 chapter takes plus one repeat of ch3 (HeyGen credits 578 before, 553 after; refill 20 Jan 2027), takes.py merge, slow_take 0.92. Render: renders/2026-12-21-agent-s2-ep13_2026-12-22_00-32-20.mp4 (42 MB), upload copy renders/ep13-send.mp4 (8.6 MB). QA: peak -1.4 dB, length OK.
Cards: 70 slides, script and cards approved ("OK" 2456) before the voice. Cover badge 第二季 · 终章.
Not done: humanizer pass on the post texts, a video-reviewer run, a full watch of the render. Article, diagrams and README row for EP13 in the series repo; ep13 code (ep13/, ci.yml, CHECKLIST.md) not committed or pushed.

## 2026-12-22 — AMD官宣：一台电脑本地跑7630亿参数DeepSeek (v1, waiting for Michael's verdict)
Platform: xhs (planned) · 9:16 · preset L (news-brief, first video) · Length: 51.5 s · Folder: videos/2026-12-22-amd-deepseek-local
Source: AMD official blog, 18 Dec 2026 (7 real screenshots with yellow highlights by shoot.mjs), closing bar-chart card 7630亿 vs 160亿.
Voice: one HeyGen take (server picked heygen-voice-1), slow_take 0.92. Render: renders/amd-deepseek-local-v1.mp4. QA: peak -1.5 dB, length OK, no gaps.
Script approved ("make one"); cards approved from the no-voice preview ("Yes and make it").

## 2026-12-23 — 新加坡行业占比：钱从哪来，十年变化 (v1, waiting for Michael's verdict)
Platform: none chosen yet · 9:16 · voice-video, plain cards · Length: 152.4 s · Folder: videos/2026-12-22-sg-economy (build.py + ../_sg_common.py)
Data: SingStat GDP tables, MOM Labour Force 2025 and employment tables; research/sg-economy-jobs-2025.md. Script: series/SG-ECONOMY-A-SCRIPT.md.
Voice: one HeyGen take (heygen-voice-1, 139.9 s), slow_take 0.92. Render: renders/2026-12-22-sg-economy_2026-12-23_01-00-12.mp4 (35 MB). QA: peak -1.5 dB, length OK, two pauses over 0.7 s (16 s, 105 s).
Script and cards approved ("Ok" 22 Dec). Do not rerun build.py without sync.py --push after it (it rewrites the sync block).

## 2026-12-23 — 新加坡工作Top10：人数、薪水、空缺 (v1, waiting for Michael's verdict)
Platform: none chosen yet · 9:16 · voice-video, plain cards · Length: 178.7 s · Folder: videos/2026-12-22-sg-jobs-top10
Data: MOM Labour Force 2025 table D8, Occupational Wage Survey June 2025, vacancy workbook Sep 2025. Script: series/SG-ECONOMY-B-SCRIPT.md.
Voice: one HeyGen take (heygen-voice-1, 163.9 s), slow_take 0.92. Render: renders/2026-12-22-sg-jobs-top10_2026-12-23_01-01-51.mp4 (37 MB). QA: peak -1.5 dB, length OK, no gaps.

## 2026-12-23 — 新加坡行业占比 v2 (钱往哪流，人往哪走)
Folder: avatar-video/videos/2026-12-23-sg-economy-v2/ · 2:35 · 12 scenes, includes 3 yearly charts 2015–2025 · render renders/2026-12-23-sg-economy-v2_2026-12-23_11-24-41.mp4 · QA ok (peak −1.5 dB, no long silences) · APPROVED by Michael 2026-12-23 ("looks good"); not posted yet
- 2026-12-24 · Claude Code 小白教程 第 1 集「15分钟学会Claude Code小白版」 · 16:9 · 8:33 · `videos/2026-12-24-s3-topic1-full/` (cards `content.py`, build `build.py`, render `render.sh`) · one HeyGen take per chapter, pace 0.92, 行代码 voiced as 航代码 · demo facts: `series/claude-code-beginner/topic1/runs/run2` · render `renders/topic1-full.mp4` · app recording clips added (`clips.sh`), v1 without them kept as `renders/topic1-full-v1.mp4` · APPROVED by Michael 2026-12-24 (video, covers, post texts) · scheduled 2026-12-24 20:30 on XHS + YouTube (https://youtu.be/GAjcOyLJvSw)
- 2026-12-24 · `videos/2026-12-24-s3-topic1-short/` · series 3 topic 1 short 「Claude Code装好后，先做什么」, 9:16, 64 s, cloned voice (one take, pace 0.92), cards from `cards.py`, timed by `build.py`, one real app clip on card 6 · render `renders/topic1-short.mp4` · script and cards approved 2026-12-24, video APPROVED 2026-12-24 · cover and post texts approved · scheduled 2026-12-24 21:30 on XHS + YouTube (https://youtube.com/shorts/mPpviAaiLbg)
- 2026-12-24 · `videos/2026-12-24-s3-topic2-full/` · series 3 lesson 2 「5张乱Excel，变成一页老板报告」, 16:9, 8:21, cloned voice (one take per chapter, pace 0.92), 34 cards from `content.py`, no app recording · demo facts: `series/claude-code-beginner/topic2-excel/runs/run2` · APPROVED by Michael 2026-12-24 (video, covers, post texts) · scheduled 2026-12-25 20:30 on XHS + YouTube (https://youtu.be/kuJ6tLfVIzA)
- 2026-12-24 · `videos/2026-12-24-s3-topic2-short/` · series 3 lesson 2 short 「Excel直接求和，为什么多了一倍」, 9:16, 67 s, cloned voice (one take, pace 0.92), 8 cards · APPROVED by Michael 2026-12-24 · scheduled 2026-12-25 21:30 on XHS + YouTube (https://youtube.com/shorts/236BCuLSQc0)
- 2026-12-25 · `videos/2026-12-25-christmas-tree/` · Christmas special 「用Claude做一棵专属圣诞树吧」, 9:16, 2:54, cloned voice (one take, pace 0.92), 14 cards plus a 20 s full-screen demo with the page music (`finish.py`, run after `render.sh`) · demo facts: `series/claude-code-beginner/christmas-tree/runs` · APPROVED by Michael 2026-12-25 ("post it now") · posted 2026-12-25 on XHS (09:07) + YouTube (https://youtube.com/shorts/5rAIgy0MQfU)
- 2026-12-28 · `videos/2026-12-28-posb-address/` · 「搬家改银行地址，我让Claude来填」, 9:16, 1:52, bun style (template-bun), cloned voice (one take, pace 0.92) · facts: one real run on 2026-12-28, bank screens drawn, invented address · script and pictures approved 2026-12-28 · voiced video, cover and post texts (`x-assistant/xhs-posb-address-post.md`, `yt-posb-address-post.md`) approved · posted on Xiaohongshu 2026-12-28 11:26 · YouTube NOT posted
- 2026-12-28 · `videos/2026-12-28-smart-buddy/` · 「POSB 免费儿童手表，这样申请」, 9:16, bun style (template-bun) · facts from posb.com.sg and the official watch guide, read 2026-12-28, plus one real application (pending) · v1 voiced at 2:22; v2 adds the Claude Code part and fixes 嘀 (first tone) · v2 voiced 2026-12-28, 2:54 (first voice kept in .v1) · approved · scheduled for 2026-12-31 12:30 on Xiaohongshu + YouTube (https://youtube.com/shorts/n-TgAw4iEqc)
