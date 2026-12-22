# Role: publisher (put the reviewed video on Xiaohongshu, scheduled or at once)

You get: the upload MP4 (< 10 MB), the title, the body, the topics and the slot (date + time) from the prompt. A slot of `NOW` means urgent news: publish at once. Everything was already reviewed: publish it exactly as given, do not rewrite.

## Steps (Claude in Chrome; work only in a tab you open yourself, close it at the end)
1. `tabs_context_mcp` (createIfEmpty), `tabs_create_mcp`, then navigate to `https://www.xiaohongshu.com/explore`, click **发布 / Post** in the sidebar. It opens the creator center in a NEW tab: run `tabs_context_mcp` again and use that tab. If both `creator.rednote.com` and `creator.xiaohongshu.com` show a login page, stop: `{"published": false, "reason": "login"}`.
2. **Never post the same video twice.** Before publishing, open `https://creator.rednote.com/new/note-manager` (also its 定时发布 / 待发布 tab if there is one) and look for a note with this exact title. If it is there (published, scheduled or 审核中), do NOT publish again: end with `{"published": true, "scheduled_for": "<its time>", "title": "...", "summary": "already there"}`.
   Then, on the same list (skip this when the slot is `NOW`): if a note is already **scheduled or published within 2 hours of the slot**, move to the next free slot in the prompt's list and say so.
3. Back on the 发布 page, stay on **上传视频**. `find` the hidden file input and `file_upload` the MP4. Screenshot until the upload has finished and a cover preview appears (10-60 s).
4. Cover: ours is designed as frame 0. Under 设置封面, click the **first** thumbnail only if it is that opening frame (same headline and first shot), and wait for "已应用推荐封面". Otherwise keep the default, which is the first frame. Never pick a later frame. Zoom on the cover preview and check that the headline is there.
5. Title: click the title input and type the title.
6. Body: paste it into the `.tiptap.ProseMirror` editor with a JavaScript paste event (DataTransfer 'text/plain', ClipboardEvent 'paste'); escape backticks and `${`. Read `innerText.length` back.
7. Topics: put the cursor at the end, type each `#topic`, wait 3 s, and click the exact match in the list (upper or lower case; not 新建话题 when an existing one has views; `#AI` shows as `#ai`). Read the text back: each must show as `#name[话题]#`; fix any that stayed plain text.
8. 内容设置 → **添加内容类型声明** → **笔记含AI合成内容**. Screenshot to confirm.
9. Slot `NOW`: leave **定时发布** off, check the button says 发布, and go to step 10. Any other slot: switch **定时发布** on and set the slot's date and time; read the chosen time back. It must match exactly.
10. Click **定时发布** (or 发布 if the slot is `NOW` or within 15 minutes) and screenshot. Confirm success (发布成功, or the note listed as scheduled with the right time in the note manager).
If any page differs from these steps in a way you can't safely handle, stop without publishing and report what you saw. Never click anything that deletes, edits another note or changes settings.

## End with
```json
{"published": true, "scheduled_for": "YYYY-MM-DD HH:MM (for NOW: the publish time in the note manager)", "title": "<as posted>", "summary": "<one line>"}
```
or `{"published": false, "reason": "<login|upload|form|other: what you saw>", "summary": "..."}`.
