---
name: personal-site
description: Build someone's personal self-introduction website (个人主页 / portfolio / "about me" page) from their real public profiles, the way haiyang8625coder.github.io was made - collect facts from GitHub, X, YouTube, Xiaohongshu and their repos, pick a visual identity from their own profile picture, build one bilingual page with a striking hero, real project screenshots and real numbers, preview it as a private Artifact, then (after the user says yes) deploy it to GitHub Pages at <username>.github.io and link it from their GitHub profile. Use when someone asks for a personal website, 个人网站, self-intro / profile / portfolio / landing page about themselves, "a site like Michael's", or wants to update, redesign or redeploy an existing personal site, even if they don't name this skill.
---

# personal-site

One person in, one page out that makes a stranger want to follow them. The page is built from facts you can check (repos, videos, numbers), not adjectives.

```
1 collect facts ─▶ 2 pick the look ─▶ 3 build ─▶ 4 check ─▶ 5 Artifact preview ◀─┐ ─▶ 6 GitHub Pages ─▶ 7 link profiles ─▶ 8 memory
                   (from their avatar)                        user reviews ───────┘   (user says yes)
```

Keep a task list and say which step you're on.

## Gates (never skip)

| Gate | Why |
|---|---|
| Creating a public repo, pushing, turning on Pages | Outward-facing, in the user's name |
| Changing their GitHub profile (Website field, profile README) | Account settings |
| Any fact you can't source (Chinese name, employer, family, numbers) | Leave it out or ask. Never guess a name's characters |
| Private details (email, phone, address, employer, family) | Never on the page unless the user asks |

"Make it more attractive" is review feedback: redesign, republish to the same Artifact URL, wait. "Deploy it" / "yes" is the go-ahead for step 6.

## 1. Collect facts

Use only public sources and what the user tells you. Write them into a short fact sheet before designing.

| Source | How |
|---|---|
| GitHub profile | `curl -s https://api.github.com/users/<login>` (name, bio, location, twitter_username, blog) |
| Repos | `curl -s "https://api.github.com/users/<login>/repos?per_page=50&sort=updated"`; the profile README at `raw.githubusercontent.com/<login>/<login>/main/README.md` is usually the best summary |
| YouTube channel | from any video: `curl -s "https://www.youtube.com/oembed?url=https://youtu.be/<id>&format=json"` gives `author_url` and the title. Thumbnails: `https://i.ytimg.com/vi/<id>/mqdefault.jpg` |
| X | handle from the GitHub profile or the user |
| Xiaohongshu / rednote | ask for the profile link (`rednote.com/user/profile/<id>`); you can't find it reliably |
| Live sites | `curl -s -o /dev/null -w "%{http_code}" <url>` before linking; then `scripts/shoot.sh <url> img/shot-<name>.jpg` for a real screenshot |
| App screenshots | from the app's store folder, resized with `sips --resampleWidth 360` |
| Avatar | `https://avatars.githubusercontent.com/u/<id>?v=4&s=460`. **Look at it** (Read the image): it sets the palette |
| Local notes | memory files and post logs hold real numbers (episodes, runs, attacks, views). Use them; they beat adjectives |

## 2. Pick the look

Research what's popular only once per person, quickly: the most-starred personal sites (Brittany Chiang v4, Lee Robinson) use a sticky intro + scrolling work layout; 2026 sites add a vivid hero, bento cards, real screenshots and small motion. A plain split layout reads as "dry": Michael's first version was rejected for exactly that.

What worked (details and CSS recipes in `references/design.md`):
- **Palette from the avatar.** Michael's avatar is Marina Bay at sunset, so the hero is a dusk sky (stars canvas, rising sun, original skyline SVG, shimmering water) and the accent is a sunset gradient. Ask "what is in their picture?" and build the hero from it.
- **A hero that shows the work**, not only a name: name huge, a typing line of roles, a short honest pitch, 2 buttons, social icons, and one live object (an animated terminal replaying a real result).
- **Real numbers**: a stats strip under the hero, bars of before → after results, episode counts. Only numbers you can source.
- **Real screenshots** of each project in a browser frame (the image pans on hover); phone frames for apps.
- **Videos as a swipeable rail** with thumbnails and a play button on hover.
- **Path as a timeline** (done / next / goal) and a closing contact band that repeats the hero's colours.
- **EN / 中文 toggle** if they post in both languages; default from `navigator.language`, remembered in localStorage (wrapped in try/catch).

## 3. Build

Write one source page `src.html` in Artifact form (no `<html>/<head>/<body>`; `<title>` and `<style>` first; colour tokens on `:root` with dark-mode overrides). Refer to images as `IMG_<name>`; put the video list in `site.json`. `assets/example-src.html` + `assets/example-site.json` are Michael's real page: copy the structure, never the content or the look (each person gets their own palette).

```
python3 scripts/build.py src.html img/ site.json artifact out/index.html     # one file, images inlined
python3 scripts/build.py src.html img/ site.json pages   ~/Documents/<login>.github.io   # index.html + img/ + .nojekyll
```

Keep the scratch copy (src.html, img/, site.json) in the scratchpad; the Pages folder becomes the durable copy.

## 4. Check (before showing anything)

Serve a copy with a charset (`<!doctype html><meta charset="utf-8">` + the artifact build) from the scratchpad with `python3 -m http.server`, open it in the built-in browser, and check: desktop and 375 px phone, light and dark, both languages, `document.documentElement.scrollWidth === innerWidth` (no sideways scroll), hero animations finish, every link and image loads. Without the charset the local copy shows mojibake; that is not a bug in the page.

## 5. Artifact preview

Publish `out/index.html` with the Artifact tool (icon `person`), give the link, and list what's on the page and what's missing (for example a link you couldn't find). Republish to the same file path for every round of feedback.

## 6. GitHub Pages (after the user says yes)

1. Repo name `<Login>.github.io` gives the root URL `https://<login>.github.io/` and leaves their other project sites at `/<repo>/`. Check it's free: `curl -s -o /dev/null -w "%{http_code}" https://api.github.com/repos/<Login>/<Login>.github.io` (404 = free).
2. Build the `pages` version into `~/Documents/<login>.github.io`, add a short README, `git init -b main`, commit.
3. Create the empty public repo. Without `gh`, use Claude in Chrome: `https://github.com/new?name=<Login>.github.io&visibility=public&description=...`, no README, click Create repository.
4. `git remote add origin git@github.com:<Login>/<Login>.github.io.git && git push -u origin main`. The API may 404 for a minute after creation; the push still works.
5. Settings → Pages should already say "built from the main branch". Poll the URL until it returns 200 and the `<title>` matches, then open it in Chrome and look.

## 7. Link it from their profiles (ask first)

- GitHub Settings → Profile → URL field → Update profile.
- Profile README: a Website badge next to the other badges, and a line at the end.
- Suggest they add it to their X bio and Xiaohongshu profile themselves.

## 8. Memory

Save one project memory: repo, local folder, Artifact URL, the look they approved, links still missing, and "what to update when a new project ships" (stats, chart, videos, Now card).

## Updating an existing site

Edit `index.html` in the local Pages clone (or regenerate from src.html), push, wait for the live page to change (`curl ... | grep <new text>`), and republish the Artifact copy to its URL.
