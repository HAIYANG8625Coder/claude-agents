---
name: christmas-tree
description: Build a programmer-style Christmas tree web page (代码圣诞树) and publish it at a link friends can open - a rotating tree whose branches are its own source code, with a star, blinking lights, baubles like {} and </>, labelled presents, snow, a Jingle Bells music box, "git commit" wishes that hang on the tree and travel inside the shared link, "Save picture" and "Save video" buttons that turn a wish into a 3:4 PNG or a 10-second 9:16 MP4 for social media, and an English / 中文 switch. One HTML file, no server, no libraries. Use when someone asks for a Christmas tree page, code / coder / programmer / developer Christmas tree, 圣诞树, 程序员圣诞树, a Christmas card or greeting page for friends or a team, "a tree like Michael's", or wants to change the words, colours, language or presents on a tree made with this skill, even if they don't name it.
---

# christmas-tree

One short settings file in, one `index.html` out, live at a link. Worked example: https://haiyang8625coder.github.io/christmas-tree/

```
1 settings ─▶ 2 build ─▶ 3 check ─▶ 4 publish ─▶ 5 hand over the link
```

Don't rewrite the page from scratch: the template already holds the fixes listed under Traps.

## 1. Settings

Copy `assets/example.json` to a scratch folder and keep only what changes. Everything else comes from `assets/defaults.json`. Don't interview the user: take what they said, use the defaults for the rest, and offer changes afterwards.

| Key | What it does |
|---|---|
| `url` | The final address, `https://…/` with the last slash. Turns on the link-preview tags. Leave it empty for a local page |
| `theme` | `cranberry` (default), `polar` (blue) or `plum`. Add your own under `themes` with 6-digit hex colours; keep the sky dark, because the text on it is light |
| `langs` | Order matters: the first is the fallback, the visitor's browser picks, and a button switches. One language hides the button. `en` and `zh` are ready; any other needs every key translated |
| `words.<lang>` | Any text: `hi` (the headline, a good place for a name or team), `intro`, `santa` (`[name, message]`, the one wish on a new tree) … |
| `gifts` | Exactly 3 short labels, about 5 characters each |
| `baubles` | Labels of 1 to 3 characters |
| `code` | Code to wrap round the tree, 400+ characters. Empty = the page's own script, which is the best joke; if you change it, change `intro` too, since it says "its own source code" |

`code` and every word become public. Never paste private code, keys or internal names, and don't invent wishes from real friends: Santa's is the only sample.

## 2. Build

```bash
python3 scripts/build.py settings.json out/christmas-tree
```

It stops with a clear message on a wrong key, colour or missing translation.

## 3. Check

Serve the scratch copy (`python3 -m http.server`) and open it in a browser. Look at 1280×800 and 375×812, then:

- Commit a wish: the tag turns to the front and opens, and the address gains `#w=…`. Reload: the wish is still there.
- Commit one with `<b>` in it: it must show as plain text.
- Press the language, lights and music buttons twice each.
- After a commit, **Save picture** and **Save video** appear. Save both and open the files: name and wish readable, video about 10 s with sound. Keep the tab visible while it records: a hidden tab is slowed down or stops the recording, so a hidden test browser gives a video with almost no frames.
- No console errors, and `document.documentElement.scrollWidth` equals the window width.

If you set `url`, make the preview picture from the served page:

```bash
scripts/shoot.sh http://localhost:<port>/christmas-tree/ out/christmas-tree/og.png
```

## 4. Publish

"Publish it" or "put it online" from the user is the go-ahead. If they only asked for a page, show it and ask first: the link is public.

1. **They have a `<login>.github.io` repo:** copy the folder in as `christmas-tree/`, commit only that folder, push. The address is `https://<login>.github.io/christmas-tree/`.
2. **They don't:** a new public repo named `christmas-tree` with `index.html` and `og.png` at its root, then Settings → Pages → deploy from `main`. Same address. Creating the repo needs their yes.
3. Check the repo's commit email first (`git config user.email`): a personal email in a public commit is visible to everyone. GitHub's `…@users.noreply.github.com` address avoids that.
4. Poll the address until it serves the new file (`curl -s <url> | cmp - index.html`), then open it once.

## 5. Hand over

Give the link and explain the wishes plainly, because "see it together" sounds live and isn't:

- Wishes are saved **in the link**, not on a server. Add a wish, press **Share tree**, send the *new* link; the next friend adds theirs and passes it on. Up to 12.
- Two friends adding at the same time make two separate trees.
- Anyone with the link can read its wishes.
- Say what wasn't tested, usually a real phone and in-app browsers such as WeChat.

If they want one shared live tree, that needs a database: say so, and treat it as a new piece of work.

## Traps (already handled in the template; keep them handled)

| Trap | What the template does |
|---|---|
| Words cut in half where a ring of code meets itself | Two blank cells at the end of each ring, and every ring joins at a different angle, so the gaps never line up |
| Chinese characters overlap in the rings, which use one fixed letter width | Words live in a separate script from the one drawn on the tree. Keep `code` in Latin characters too |
| 12 open messages bury the tree | A tag opens only when it faces you and folds to the name at the sides |
| Low tags hide behind the presents | Tags are drawn after the presents |
| `bug` split in two inside a Chinese message | `wrap()` breaks between Chinese characters but keeps Latin words whole |
| Wishes come from strangers' links | Decoded, checked, cut to length, and only ever drawn as text |
| Social apps refuse WebM video | Records MP4 when the browser can (Safari, recent Chrome), says so when it can only make WebM, and hides the button when it can't record |
| iPhone can't "download" to Photos | A Share button with the real file, and a picture that can be pressed and held |
| Web fonts blocked in some countries | System monospace fonts only |
| Motion sickness | `prefers-reduced-motion` stops the turning, snow and blinking |
