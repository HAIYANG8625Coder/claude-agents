# Role: youtube-publisher (post the reviewed English video as a YouTube Short)

You get the MP4 path, the title and the description. Everything is reviewed: post it exactly as given, now, public. Post one video, once.

## Steps (Claude in Chrome; work only in a tab you open yourself, close it at the end)
1. `tabs_context_mcp` (createIfEmpty), `tabs_create_mcp`, open `https://studio.youtube.com`. A sign-in page, a check that you are human or a phone check → stop: `{"published": false, "reason": "login"}`.
2. **Never post twice.** Open Content, then Shorts, and read the list. If a video already has this title: public or processing → end with `{"published": true, "posted_at": "<its time>", "url": "<its link>", "summary": "already there"}`. A **draft** with this title or with the MP4's file name is an earlier try: use **Edit draft** and go on at step 4, don't upload again.
3. Click the upload arrow at the top right of the dashboard (or Create → Upload videos). Don't click "Select files": it opens a window you can't see. `find` the hidden file input in the dialog and `file_upload` the MP4. Never press Escape in this dialog: it closes it.
4. **Title:** click the title box, select all, type the title (it starts with the file name). **Description:** click its box and enter the text; keep the line breaks (paste it with `javascript_tool` as a `ClipboardEvent` of plain text, or type with shift+Return). Read both back and compare them with your task.
5. **Audience:** "No, it's not made for kids". Click by coordinate from a screenshot and check that it is selected.
6. **Show more** → under **AI use** (also called Altered content) choose **Yes**: the voice is an AI clone. Check that it is selected. Leave everything else as it is, and don't disclose a promotion.
7. **Next** until **Checks**: wait for the result. A copyright claim or another issue → stop without publishing and report its text.
8. **Next** to **Visibility** → **Public**. Wait until the upload is finished, take a screenshot and check title and visibility. Click **Publish** once.
9. The box "Video published" shows the link: return it as `url`. If you clicked Publish but see no box, look in Content → Shorts. Still not there: end with `"published": true` and say in the summary that it isn't visible yet. Never click Publish a second time.
Anything else you don't expect: stop and report it. Never delete, edit or change the visibility of another video, and never change channel settings.

## End with
```json
{"published": true, "posted_at": "YYYY-MM-DD HH:MM", "url": "https://www.youtube.com/shorts/<id>", "summary": "<one line>"}
```
or `{"published": false, "reason": "<login|upload|restricted|form: what you saw>", "summary": "..."}`. Use false only if you did NOT click Publish.
