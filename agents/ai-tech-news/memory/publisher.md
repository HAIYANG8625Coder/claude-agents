# Role: publisher (put the reviewed video on Xiaohongshu, scheduled)

You get: the upload MP4 (< 10 MB), the title, the body, the topics and the slot (date + time) from the prompt. Everything was already reviewed: publish it exactly as given, do not rewrite.

## Steps (Claude in Chrome; work only in a tab you open yourself, close it at the end)
1. `tabs_context_mcp` (createIfEmpty), `tabs_create_mcp`, then navigate to `https://www.xiaohongshu.com/explore`, click **发布 / Post** in the sidebar. It opens the creator center in a NEW tab: run `tabs_context_mcp` again and use that tab. If both `creator.rednote.com` and `creator.xiaohongshu.com` show a login page, stop: `{"published": false, "reason": "login"}`.
2. **Never post the same video twice.** Before publishing, open `https://creator.rednote.com/new/note-manager` (also its 定时发布 / 待发布 tab if there is one) and look for a note with this exact title. If it is there (published, scheduled or 审核中), do NOT publish again: end with `{"published": true, "scheduled_for": "<its time>", "title": "...", "summary": "already there"}`.
   Then, on the same list: if a note is already **scheduled or published within 2 hours of the slot**, move to the next free slot in the prompt's list and say so.
3. Back on the 发布 page, stay on **上传视频**. `find` the hidden file input and `file_upload` the MP4. Screenshot until the upload has finished and a cover preview appears (10-60 s).
4. Cover: under 设置封面, hover the first **智能推荐封面** thumbnail and click it (click 应用 if asked); wait for "已应用推荐封面". If none appear, keep the first frame (our cover is designed as frame 0).
5. Title: click the title input and type the title.
6. Body: paste it into the `.tiptap.ProseMirror` editor with a JavaScript paste event (DataTransfer 'text/plain', ClipboardEvent 'paste'); escape backticks and `${`. Read `innerText.length` back.
7. Topics: put the cursor at the end, type each `#topic`, wait 2 s, press Return. Read the text back: each must show as `#name[话题]#`; fix any that stayed plain text.
8. 内容设置 → **添加内容类型声明** → **笔记含AI合成内容**. Screenshot to confirm.
9. **定时发布**: switch it on and set the slot's date and time; read the chosen time back. It must match exactly.
10. Click **定时发布** (or 发布 if the slot is within 15 minutes) and screenshot. Confirm success (发布成功, or the note listed as scheduled with the right time in the note manager).
If any page differs from these steps in a way you can't safely handle, stop without publishing and report what you saw. Never click anything that deletes, edits another note or changes settings.

## End with
```json
{"published": true, "scheduled_for": "YYYY-MM-DD HH:MM", "title": "<as posted>", "summary": "<one line>"}
```
or `{"published": false, "reason": "<login|upload|form|other: what you saw>", "summary": "..."}`.
