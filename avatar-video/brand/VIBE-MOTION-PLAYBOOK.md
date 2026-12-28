# Vibe Motion tutorials (光郡's way of editing with AI)

Learned on 2026-12-27 from the Xiaohongshu creator 光郡 (ad director, 3.5K followers, 40.2K likes and saves). Used by the `tutorial` skill. We copy the method, never his mascot, blue look, cover, wording or face.

**What was studied:** `属于未来的剪辑方式VibeMotion保姆级教程` (11:45, 1,789 likes, 3,188 saves) sampled from start to 11:14, and `公开我用AI剪辑最朴素的工作流` (3:57, 651 likes, 916 saves), roughly 0:23-2:30. Frames and captions only, about one every 6-8 s, no sound. So nothing here covers his music, voice or exact cutting rhythm.

## His idea
AI edits by writing code, and the result depends on what is decided before AI is opened: he writes the script himself and has the picture in his head. Fancy skills and workbenches matter less.

## His workflow
| Step | What he does | Us today |
|---|---|---|
| 1 Folder | One project folder, fixed subfolders: script, raw footage, references, visuals, sound, motion, edit, temp, previews, final | Have it (video folder + template) |
| 2 Rulebook | `AGENTS.md` at the top: AI reads his old videos and writes down his habits (opening, fonts, colours, motion), keeping lasting habits apart from one-off ideas | Have it (the skills + `DESIGN.md`) |
| 3 Script | Writes it himself. Under a line he adds a bracket: what the picture should be | Partly: `content.py` names a card, not why |
| 4 Rough cut | AI matches speech to the script, removes mistakes and repeats, keeps the best take and natural breaths. No captions, music or effects yet | Not needed: cloned voice, no retakes |
| 5 Music | Before the pictures: AI listens to the speech and places music by section (light for explaining, following the pace for demos, slower for reflection) | **Gap:** the tutorial has no music step |
| 6 Picture plan | AI plans every shot from the seven purposes below | **Gap** |
| 7 Effects | Shows a reference clip and says what moves, or uses the exact name of the effect | **Gap** |
| 8 Review | Draws a box on the frame and writes the change; AI gets time code + position + note. Whole-video notes kept apart. Repeats until happy (his drawing says v8) | **Gap:** Michael's notes come as free text |
| 9 Look back | AI lists what was changed, updates the rulebook, and turns a repeated type of video into a skill | Partly |

## Choose the picture by its purpose
First ask what the viewer should understand or feel at this line. Then:

| The line should... | Show |
|---|---|
| show an attitude or feeling | a person and their reaction; for us an illustration, as we have no face on camera |
| be believed | the real thing: recording, original record, same-condition comparison |
| explain a cause | one thing changes, and we watch what follows |
| keep people or roles apart | fixed side, colour and object for each |
| surprise or be funny | let the viewer know earlier, later or together with the character |
| compare | side by side, or the same spot switched |
| explain a place or a path | follow one object through it |

Without this, he shows, AI turns each word of the sentence into a card with an emoji. Also one main thing per moment (the "staging" rule from Disney's animation principles).

## How his tutorials are built
- **Opening (about 20 s):** bold claim, promise, proof (his editor unopened for months), results shown before/after, then what you will get.
- **Then** clears up a wrong belief, prepares tools and folders, and does the work in order. Black numbered cards split the chapters.
- **Seven kinds of shot take turns:** talking, keywords beside the head, full card, screen recording with zoom, prompt card, drawn metaphor, old film clip. Neighbouring samples nearly always showed a different picture.
- **Prompt card:** the whole prompt on screen, only the 2-3 key lines highlighted.
- **Recording:** zoomed to the one control that matters, the rest blurred or out of frame.
- **One look throughout:** three main colours plus one accent, one title font, one small character in almost every shot.
- **Save reason:** a page with every step's prompt. The top comments ask for it. Saves are 1.8 times likes on the long tutorial.
- **Ending:** a personal thought, not only a recap.

## Effect names worth using in a request
视差 parallax (near moves faster than far) · 希区柯克变焦 dolly zoom · 像素排序 pixel sorting

## Watch out
- Film clips, memes and commercial songs in his videos belong to others. We use our own drawings, recordings and licensed music.
- One creator, two videos: these are ideas to test, not proof of what brings views.

## His open-source tools (checked 2026-12-27, READMEs only, nothing installed)
GitHub: `github.com/guangjun5952` (37 public repos; the profile links back to his Xiaohongshu account).
- `video-review-vscode` (MIT): step 8, draw on the frame and copy time + position + note for the AI. VS Code or Codex.
- `production-board` (MIT, a Claude skill): steps 3 and 6, script to a draggable timeline preview in one HTML file.
- `motion-archive` (MIT code): step 7, 23 Remotion templates; about 768 MB download. Photos, music, logos and fonts inside keep their owners' rights. Remotion, not HyperFrames, so a source of ideas for us.
- `asset-discovery` (licence unclear on GitHub): finding footage with licence checks.
- Not found among the repos: the tutorial's `AGENTS.md` and its page of step-by-step prompts.
