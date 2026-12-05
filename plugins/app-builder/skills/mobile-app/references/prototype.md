# H5 prototype

The prototype is a review tool. It should feel like the app on a phone, so the user can judge flows and wording before any native code exists.

## Build it

- **One HTML file**, no build step, no external requests (inline CSS, JS and SVG icons). Write it to the scratchpad, publish it as an Artifact, and later copy it into the app repo as `prototype/index.html`.
- Before the first publish in a session: call the Artifact tool's `quickstart` (intent `other`) and load `artifact-design`. If the page needs voice input, load `artifact-capabilities` and declare `dictation` (the browser's own speech API is not available inside Artifacts).
- **Phone frame on desktop, full screen on a phone**: a ~390 × 844 frame centred on wide screens; edge to edge under 500 px wide.
- **Real navigation**: the same tabs, modals and pages as planned. Every button does something. Back works.
- **State in memory**: adding a record changes totals, charts and lists right away. A "reset demo" control restores the sample data.
- **Sample data that looks real**: a month or two of plausible entries in the user's world (local shops, real price levels, both currencies). Mark it clearly as demo data.
- **Both languages and both themes** if the app has them, switchable from the settings screen like in the real app.
- **Label features**: a small, dismissable "F3" tag or a feature index page helps the user say "change F7". Keep tags out of the way of the UI itself.
- Use the same words in the prototype that the app will use. The prototype's text becomes the app's text.

## Check before showing it

Open it in the browser pane and click through every F-feature yourself:
- console errors (`read_console_messages`)
- every tab, modal, back button; add → edit → delete round trip
- narrow width (phone) and the desktop frame
- language and theme switch on every screen
- long text and big numbers don't break layouts; empty states exist

Pitfalls seen in 狮熊账本's prototype:
- flex children collapsing in the phone frame (`flex: none` on fixed-height parts)
- a sheet left open under another sheet (close the voice sheet before opening the draft)
- horizontal chip rows that can't scroll
- "this month" labels shown on past months
- form fields in an order that doesn't match how people think (amount → category → account → date → note)

## Review loop

Each round:
1. Change only what was asked (plus fixes you found), republish to the **same** Artifact URL.
2. Reply with: what changed by F-number, anything you couldn't do and why, and what to try.
3. Ask for more changes or approval.

New feature requests get new F-numbers and are built into the prototype first, for example "add voice entry" became F16 and was tried in the prototype before the app existed.

Approval is a clear yes to building ("looks good, go ahead"). Then record the approved F-list, including the agreed details (default values, wording, order), in the plan and memory. Anything not on the list is not built without asking.
