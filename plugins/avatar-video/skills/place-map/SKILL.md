---
name: place-map
description: Make a 9:16 satellite-map video (城市家底地图 / 公司地图, after 万物图谱) that introduces one city or country through its companies, products, food, landmarks or schools - the place turns red on a real satellite map, the camera flies from area to area, each one lights up white with its logo or name while a counter runs, then the whole map fills and asks 还漏了哪家？ Covers the research, episode plan, script, map, Michael's cloned voice, covers and hand-over for posting. Use whenever Michael wants to introduce a city, country, province or region in a video, asks for a 公司地图 / 家底地图 / 城市地图 / 国家地图 video, "like 万物图谱", "like the Singapore map video", "which companies are in <place>", "what is <place> famous for" as a video, or the next episode of 新加坡公司地图, even if he doesn't name this skill. Not for a news story (news-brief), a tutorial, or a chart of numbers.
---

# Place map (a city or country, lit up company by company)

One video = one place + one theme + 8-14 things people already know. It works because viewers check the map against what they know: a surprise first ("你背的小CK，总部其实在新加坡"), quick recognition in the middle, and a gap to fill in the comments at the end.

The picture is code: free satellite tiles, real borders and an HTML timeline rendered with HyperFrames. It costs no video credits. Only the voice uses HeyGen.

Worked example: `avatar-video/brand/place-map/example/place.json` (新加坡 episode 1, approved and posted 2026-12-28).

`$S` below is this skill's `scripts/` folder as an absolute path, and `$V` is the voice-video skill's `scripts/`. Before any `node` or `npx`: `export PATH="$HOME/.local/node/bin:$PATH"`.

## Michael approves at four points
1. the list and script, 2. the silent map, 3. the voiced video, 4. the post. Stop at each one and wait. A changed script after the voice means a new take, so the picture is approved while it is still silent.

If he only names a place, propose the theme and list yourself; don't send him a questionnaire.

## 1. Choose the theme and the list
- Decide what the place is best at: 本地品牌, 国际巨头, 产品和特产, 吃的喝的, 大学, 地标, or a mix with one or two facts (population, GDP). A mix suits a country or a first video about a place. A single theme suits a series.
- Collect widely, then keep what a Chinese-speaking viewer already knows, plus one big surprise. More than 14 on one map becomes unreadable: split it into episodes, each item in one episode only. For a series, save the plan to `avatar-video/series/<PLACE>-MAP-PLAN.md` (`SG-COMPANY-MAP-PLAN.md` is the model).
- Check every item in current sources: does it still exist, where exactly is it, and what is that site? Offices move and companies get sold, so memory is not enough. Put the source link in the item's `source`. No source, no place in the video.
- Give each item an honest tag: 总部 / 全球总部 / 双总部 / 区域总部 / 办公室 / 工厂 for companies, 发明地 / 产地 / 特产 for products. A branch office called 总部 is the mistake commenters find first.
- Read `references/sources.md` before you pick a border or logo. It covers borders that must not be shown carelessly on Chinese platforms, licences and logo rules.

## 2. Write the script
About 25 seconds: 100-130 Chinese characters for 12-14 items, 60-90 for 8. Written for the ear:

1. **Hook**: the surprise, naming the first item. Don't open with "今天带大家看看".
2. **Middle**: group 2-3 items a line by how people use them ("打车的 Grab，网购的 Shopee"). The few words before a name are what gives the camera time to fly, so avoid bare lists of names.
3. **Finale**: "最后一个，…" the best-known one, on the full map.
4. **Question**: "还漏了哪家？", then the next episode or place.

A fact line with a big number (`card`) goes before the first item or between two groups, one or two at most. Send the list (name, tag, place, source) and the script to Michael in one message, and wait.

### What the first numbers say (视频号, 4 episodes, 2026-12-29; early signs, not proof)
Data: `avatar-video/research/2026-12-29-wechat-map-numbers.md` (local only, not in the repo).
- **Names the viewer already knows.** World brands (173,000 views) and Chinese brands (54,000) went far beyond local ones (4,000). If the theme is little known, keep only the names with a surprise attached and drop the rest.
- **Hook = a brand they know + a place they don't expect**, with the first logo lit within about 2 s. The biggest loss is in the first 4-5 s.
- **22-27 s and 9-11 items.** The two biggest hits ran 22-23 s with 11 items; the weakest had 14.
- **Short ending.** Aim for 5 s or less after the last logo lights up; a finale fact may add 2-3 s.
- **Say what each site is.** The top comments argued about 总部. Put 全球总部 / 亚太总部 / 办公室 in the tag, and say it aloud when the hook depends on it. The argument brings comments, but the claim must be right.
- Don't answer political comments, and don't write hooks that invite them.

## 3. Build the silent map
```bash
python3 -I $S/new_video.py avatar-video/videos/<date>-<place>-map
cd avatar-video/videos/<date>-<place>-map
# fill in place.json (references/place-json.md), put the logos in assets/logos/
node $S/fetch_map.mjs            # border, water, satellite: about a minute, once per place
python3 -I $S/build.py           # index.html; silent with estimated times until there is a voice
npx hyperframes check
npx hyperframes snapshot --at 0,<one time per item>,<last seconds>
```
`fetch_map.mjs` runs again only when `border`, `areas` or `water` changes. For the next episode of the same place, copy `data/map.json` and `assets/*.jpg`.

Act on what `build.py` prints:
- **TOO SMALL**: remove items or change the areas; a shrunken logo is unreadable on a phone.
- **Large city, companies all in the centre** (杭州, 重庆, 成都): don't draw the whole municipality. The spread pushes names onto the wrong suburb, and locals notice at once (阿里巴巴 landed on 千岛湖). Join the central districts with a list in `border.osm`, set `"spread": 0` (up to 1), look up each address on OpenStreetMap, and say 主城N区 in `note`. This is all in `place.json`; don't change the scripts for it.
- **real address lies outside its own coloured area**: lower `spread`. A company map can accept it (分区仅为示意 is on screen); a landmark on the wrong island looks like a mistake.
- **lights only 0.x s after the one before**: add words to that line.

Render one video at a time and look at its first frame: with three renders running at once, two videos started without the satellite picture (2026-12-30).

Look at the snapshots yourself: the outline follows the real coast, logos are the right ones and readable, nothing covers the opening title, and the final map is full. Then render, send the silent video, and wait.

## 4. Voice
Once the silent map is approved, follow voice-video steps 0, 2 and 3 only (setup, one take, pace 0.92). `build.py` has already written `script.json`; don't run its `sync.py`, because this skill does its own timing.
```bash
zsh $V/heygen_take.sh <folder>                                   # these three from the repo root
python3 -I $V/slow_take.py <folder> 0.92
python3 -I $V/build_vo.py <folder> --dir .voice-heygen-full-0.92
cd <folder> && python3 -I $S/build.py                            # retimes everything to the spoken words
python3 -I $S/mix.py <music file>                                # voice + quiet music + a pop per item
npx hyperframes check && npx hyperframes render --output renders/<name>.mp4
```
Words the voice misreads are spelled by sound in `say` and correctly in `show` (昇菘 is said as 升松, with `"at": "升松"` on the item). Run `$V/qa.py`, look at frames at every light-up, and listen for names. Use music he has the right to use; leave it out if unsure. Send the video, and wait.

## 5. Covers and posts
`python3 -I $S/cover.py` makes `cover/xhs-3x4.png` and `cover/shorts-9x16.png` from the finished map and the `cover` text. Then hand over to `xhs-post` (Chinese) and `youtube-post`, which have their own approval steps. In both:
- series title: `<place>公司地图 第N集：<topic noun>｜<line>`, at most 20 characters on Xiaohongshu;
- first comment: the 还漏了哪家？ question. Answers feed the next episode;
- mark AI-generated content, and re-check addresses if more than a week has passed.

Log the video in `avatar-video/videos.md`. For a series, compare episodes 1 and 2 after three days before making more.
