---
name: wechat-channels-post
description: Write the short title, description and hashtags for a finished video and (after Michael approves) upload and publish or schedule it on his WeChat Channels account (视频号) through 视频号助手 in Chrome. Use when Michael runs /wechat-channels-post <video path or folder>, asks to post / upload / publish / schedule a video on 视频号, WeChat Channels, "WeChat channel" or 微信视频号, or when a video skill hands a video over for 视频号. Not for 公众号 articles, WeChat chat messages or Moments (朋友圈).
---

# WeChat Channels post (视频号)

Flow: **find the video, its facts and cover → write short title, description, hashtags → check → Michael approves the text, cover and time → upload in 视频号助手 → fill the form → publish or schedule → log.** Nothing goes public or gets scheduled without his clear yes. If he only asked for a test, stop before 发表.

This skill only publishes. The video skills make the video; `/xhs-post` and `/youtube-post` handle the other platforms, each with its own approval.

**Keep the account safe:** it hangs on Michael's personal WeChat. Only post videos he approved, one at a time. No automatic likes, comments, follows or private messages, and no bulk uploads.

## 0. Before first use
- **Claude in Chrome** connected. Account: **MichaelAgent** (2026-12-29).
- **Login is a WeChat QR code, and only Michael can scan it.** Opening the form while logged out redirects to `/login.html`. Stop, ask him to scan it with his phone, and wait. Check the login before a long job that ends in posting.

## 1. Find the video and its facts
- Use the path after the command: an MP4, or a video folder (`avatar-video/videos/<folder>/`, the finished file in `renders/`, not a `silent`, `preview`, `small` or `720` copy). Nothing given → ask and stop.
- Note duration, width × height (`ffprobe`, or `mdls -name kMDItemDurationSeconds -name kMDItemPixelWidth -name kMDItemPixelHeight <mp4>`) and size in MB. The page accepts up to 8 hours and 20 GB, and recommends 1080p or more.
- **Which cut:** if a 9:16 version exists, prefer it (people watch on phones).
- **Cover:** a 3:4 image (JPG or PNG), usually the Xiaohongshu cover (`covers/*xhs*.png`, `cover/xhs-3x4.png`). Look at it first. WeChat's automatic cover is the first frame, which can be nearly blank.
- **Text source:** start from `x-assistant/xhs-<slug>-post.md` if there is one; its facts are already checked. Look in `x-assistant/posts.md` for the series name and whether this video is already on 视频号.

## 2. Write the post
Chinese by default; another language if Michael asks. Save to `x-assistant/wx-<slug>-post.md`:

```
# 短标题
<6–16 字; topic first>
# 描述
<first line = the hook with the search keyword>
<2–6 short lines: what the viewer gets>
<honesty lines: example data, results differ, AI-cloned voice>
<3–5 hashtags on the last line>
```

- **Short title rules (read from the form's own errors):** 6 to 16 字, where an English letter, digit or space counts as half. The only symbols allowed are 书名号《》, 引号, 冒号, 加号, 问号, 百分号 and ℃. No comma (use a space), ｜, ！, 。 or emoji. So a Xiaohongshu title often needs rewriting.
- **Series:** keep the series name and episode number (`第N集`); shorten the rest.
- **Description:** at most 1,000 characters, hashtags included.
- Fix lines that only fit another platform: no "小红书", "YouTube" or "主页有完整教程" unless that is true on 视频号. A prompt promised "在评论区" must go in the description, or in a comment Michael adds.
- No secrets, private data or children's names. Every number must match the video. Stock or crypto topics say 不构成投资建议.
- Keep the English words token and skill (not 词元, 技能).
- **Humanizer pass:** invoke the `humanizer` skill (embedded mode) on the title and description, keeping every fact and number.
- **Check:** `python3 -I .claude/skills/wechat-channels-post/scripts/check.py x-assistant/wx-<slug>-post.md`. Fix and re-run until every line says OK.

## 3. Ask Michael
Show the short title, description, cover, check output and these settings:
- **Time:** now, or 定时 with an exact date and time (SGT).
- **位置:** 不显示位置. WeChat fills in a guess (it chose 吉隆坡 on 2026-12-29).
- **视频标注:** `Contains AI-generated content` for any video with his cloned voice, avatar or AI pictures.
- **声明原创: on, always, for videos he made** (his standing rule, 2026-12-31). Don't ask about it separately: put `原创: on` in the settings shown for approval, and his yes to the post covers it. Ticking it opens a dialog: tick the agreement (《原创声明须知》 and 《使用条款》), then 声明原创. Leave it off, and say why, only when the video is mainly someone else's footage or a repost. If the dialog shows different terms, stop and show him.
- **合集, 链接, 活动:** none unless he asks.

Ask one question with the time in it, e.g. "Publish this on 视频号 now?" **Stop and wait** for a clear yes. After changes, run `check.py` again and show the final text.

## 4. Upload (Claude in Chrome)
Load in one ToolSearch call: tabs_context_mcp, navigate, computer, find, javascript_tool, file_upload, browser_batch, tabs_close_mcp.

The form sits in the shadow root of `<wujie-app>`, and its code runs in a hidden iframe. So `find` and `read_page` **can't see the form**: click by coordinates from a fresh screenshot and read values back with JavaScript.

1. Open `https://channels.weixin.qq.com/platform/post/create` in a new tab, wait 5 s, screenshot. Expect 发表动态 with an empty upload box.
2. **Video, 10 MB or less** (the limit of `file_upload`): use the **helper** below with `KIND = 'video'`. **Bigger:** use the **parts helper** below; it keeps the original file and needs nothing from Michael (worked with 13.8 MB on 2026-12-29). If it fails, put a clearly named copy on the Desktop and ask him to pick it in the upload box.
3. Wait about 10 s (longer for big files) and screenshot until the preview plays and 封面预览 appears.
4. **Cover:** click 编辑 on the cover preview. In 编辑封面 use the helper with `KIND = 'image'`, wait 4 s, check that both previews show the right image, click **确认**. The page says 封面已更新. Saving can take 6 to 10 s: screenshot that the new cover shows before typing, or the text is lost.
5. **Description:** click the box and `type` the text; line breaks and `#话题` work as plain typing. The box grows and **moves everything below it**, so take a new screenshot before the next click.
6. **Short title:** click, cmd+a, `type`. A red line under it means a rule is broken, and 发表 stays grey.
7. **位置:** open the list and pick **不显示位置** (first row).
8. **视频标注:** open the list and pick the agreed label.
   **合集** (if agreed): open 添加到合集 and pick the name. For a new one choose 创建新合集: at most 10 characters, and the title can't be changed later. A new collection isn't selected for you; open the list again and pick it. 推荐合集 is only WeChat's suggestion.
9. **定时** (if agreed): select 定时, click the 发表时间 box, click the day, then click the 时间 box at the bottom of the calendar, cmd+a, `type` HH:MM, and click empty space to close it. The box must read exactly `YYYY-MM-DD HH:MM`. 保存草稿 is grey while 定时 is on.
10. **Read back** before the final click, and compare with the post file:
    ```js
    { const r = document.querySelector('wujie-app').shadowRoot;
      JSON.stringify({ desc: r.querySelector('.input-editor').innerText,
        title: r.querySelector('input[placeholder*="短标题"]').value,
        schedule: [...r.querySelectorAll('input[type=radio]')].map(i => i.checked) }) }
    ```
    Screenshot the cover, 位置, 发表时间 and 视频标注 too.
11. With Michael's yes, click **发表** once. The button spins, then the page moves to 视频管理 by itself (within about 8 s). Find the video there with its time. Right after publishing the list can show it twice and the 合集 count can lag by a minute: reload before you judge. If it isn't there, say so; don't click or upload again without asking (it could post twice). A new dialog (terms, phone check, original declaration) → stop and show Michael.
12. Close the tab. After a test or a cancelled post, first click 删除 under the video and clear the description, so nothing can be published by accident. Chrome may refuse to close a form with unsaved text; then leave the tab open and tell Michael.

If the page looks different from these steps, stop and tell Michael what you see.

### Helper: put a file into the hidden input
a. Add a temporary input to the main page:
```js
{ const h = document.createElement('input'); h.type = 'file'; h.id = 'tmp-helper';
  h.setAttribute('aria-label', 'temporary upload helper');
  h.style.cssText = 'position:fixed;top:4px;left:300px;z-index:99999';
  document.body.appendChild(h); 'added' }
```
b. `find` "temporary upload helper", then `file_upload` the absolute path to that ref.

c. Hand the file over. It must be **rebuilt with the iframe's own `File`**: the cover editor silently ignores a file made by the main page.
```js
{ const KIND = 'video'; // or 'image'
  const h = document.getElementById('tmp-helper'), f = h.files[0];
  const t = document.querySelector('wujie-app').shadowRoot.querySelector(`input[type=file][accept*="${KIND}"]`);
  const w = [...document.querySelectorAll('iframe')].map(i => i.contentWindow)
    .find(w => { try { return t instanceof w.HTMLInputElement } catch (e) { return false } });
  const dt = new w.DataTransfer();
  dt.items.add(new w.File([await f.arrayBuffer()], f.name, { type: f.type }));
  t.files = dt.files;
  t.dispatchEvent(new w.Event('change', { bubbles: true }));
  h.remove(); 'passed ' + f.name + ' ' + f.size }
```

### Parts helper: a video over 10 MB
1. `split -b 9000000 <mp4> <scratchpad>/parts/part-` and note `shasum -a 256 <mp4>`.
2. Add one temporary input per part (class `tmp-part`, `aria-label` "temporary part helper N"), `find` them, and `file_upload` one part to each, in order, one call per part.
3. Join and hand over. It stops if the joined file isn't identical to the original:
```js
{ const NAME = '<slug>.mp4', SHA = '<sha256>';
  const parts = [...document.querySelectorAll('.tmp-part')].filter(h => h.files.length).map(h => h.files[0]);
  const buf = await new Blob(parts).arrayBuffer();
  const hex = [...new Uint8Array(await crypto.subtle.digest('SHA-256', buf))].map(b => b.toString(16).padStart(2, '0')).join('');
  let out = 'HASH MISMATCH';
  if (hex === SHA) {
    const t = document.querySelector('wujie-app').shadowRoot.querySelector('input[type=file][accept*="video"]');
    const w = [...document.querySelectorAll('iframe')].map(i => i.contentWindow)
      .find(w => { try { return t instanceof w.HTMLInputElement } catch (e) { return false } });
    const dt = new w.DataTransfer();
    dt.items.add(new w.File([buf], NAME, { type: 'video/mp4' }));
    t.files = dt.files; t.dispatchEvent(new w.Event('change', { bubbles: true }));
    out = 'hash ok, passed ' + buf.byteLength;
  }
  document.querySelectorAll('.tmp-part').forEach(e => e.remove()); out }
```

### Comment with the official links (only when Michael asks)
Open `https://channels.weixin.qq.com/platform/interaction/comment`, click the video, **写评论**, type on one line, check the screenshot, click **评论** once ("已评论" appears). To pin it (if he agrees): `…` on the comment → 置顶; an orange 置顶 mark appears under it. The count in the left list can read 0 until you open the video. Only use official URLs the video relied on, and open each one first (a dead POSB link silently redirected to the homepage on 2026-12-29). Links show as plain text on this page, so never promise they are clickable.

## 5. Log
Append to `x-assistant/posts.md`:

```
## YYYY-MM-DD (视频号) — <短标题>
Status: <published / scheduled for YYYY-MM-DD HH:MM SGT> · <duration>
Post file: x-assistant/wx-<slug>-post.md
Video: <path> (<size> MB) · cover <path>
Settings: 位置 none · 视频标注 <label> · 原创 <yes/no> · 合集 <name or none>
```

Tell Michael in two lines: published, scheduled or not, and what is left for him. Offer to commit the post file; commit only on his yes.

## What is tested
2026-12-29: one practice run, then three real posts (12 to 20 MB, 9:16, published at once, in a new 合集). Upload in parts, cover, description, title, location, label, collection and the 发表 click all worked as written. 

Same day, a real 定时 post (22 MB, for 2027-01-01 12:30): the arrow to the next month works; the page says 已发表 for a scheduled video too, so check 视频管理, which shows `将于2027年01月01日 12:30发表`. Its new 合集 counts 0 until then. Fill in the description only after the video has loaded: text typed right after the hand-over was lost.

2026-12-30, changing the time of a scheduled post: 视频管理 → hover the video → **修改并重新发表**. The form opens with the video, cover, text, 位置, 合集, 原创 and old time filled in, so nothing is uploaded again. **视频标注 comes back empty: set it again.** Change 发表时间, read back, click 发表 once; the list then shows the new time and no duplicate. 推荐合集 has a 添加 link that selects the collection in one click. A 48 MB video in six parts also worked.

Not yet seen: a scheduled post going live, 保存草稿, and a 16:9 video's cover shape. Go slowly there, then update this section.
