---
name: mobile-app
description: Turn one app idea into a real iOS + Android app (Expo / React Native, TypeScript), the way 狮熊账本 (Lion & Panda) was made - plan the features, build a clickable H5 (HTML) prototype the user reviews and changes until they approve it, then build the native app from the approved features only, test it on the iPhone simulator and an Android emulator, and prepare the App Store and Google Play releases. Use when Michael runs /mobile-app <idea>, or asks to make / build / design an app for iPhone, Android, iOS, 手机 App, 小程序-like H5 demo, "both platforms", or to turn an idea or requirement into an app, even if he doesn't name this skill. Also use to continue an app that is mid-way through these stages (prototype review, build, testing, store prep).
---

# mobile-app

One requirement in, a real app on both platforms out. The heart of it is a **review gate**: nothing native gets built until the user has clicked through an H5 prototype and approved it. Changing an HTML page takes minutes; changing a built app takes hours.

```
idea ─▶ 1 plan ─▶ 2 H5 prototype ◀─┐ ─▶ 3 build app ─▶ 4 icon ─▶ 5 test iOS ─▶ 6 test Android ─▶ 7 repo ─▶ 8 store prep ─▶ 9 publish
                     user reviews ─┘ (loop until "approved")                                                         (user's accounts)
```

Keep a task list for the stage you're in, and tell the user which stage you're at. Save the app's status to memory at the end of each stage (see "Memory"), so a later session can pick it up.

## Gates (never skip)

| Gate | Who | Why |
|---|---|---|
| Plan answers (name, platforms, scope, data) | user | Everything after depends on them |
| **Prototype approved** ("go ahead", "approved", "looks good, build it") | user | Only approved features get built |
| Icon choice | user | It's their brand |
| Creating a GitHub repo, making it public, a licence in their name | user | Outward-facing |
| Licences (Xcode, Android SDK), `sudo` commands | user runs them | Accepting terms is theirs |
| Developer accounts (Apple US$99/yr, Google Play US$25), signing keys and their passwords | user | Payment and identity |
| Submitting for review / production release | user says yes | Publishing |

Feedback on the prototype is not approval. "Add voice" means: change the prototype, show it again, wait.

## 1. Plan

Read the idea, then ask only what changes the design. Usually 3–5 questions in one message, each with a suggested default:
- Name: offer 4–6 names (Chinese + English if the user is bilingual), or ask for theirs.
- Platforms: iOS, Android or both (default both, one Expo codebase).
- Scope specifics that change data or screens (for 狮熊账本: which currencies).
- Data: offline only (SQLite on the phone) or accounts + sync (needs a backend: say what that costs).
- Languages of the UI.

Then write the plan: who it's for, the feature list **numbered F1…Fn** (each one line, grouped: recording / seeing / planning / settings), screens and navigation (tabs + modals + pages), data model, tech choice, and what is out of scope. The F-numbers are how the user approves or cuts features later.

## 2. H5 prototype and review loop

Build one self-contained HTML file that behaves like the app: every F-feature clickable with realistic sample data. Details, checklist and pitfalls: `references/prototype.md`.

- Publish it as a private Artifact (it opens in the user's Claude app, works on their phone, and the URL stays the same across updates). Keep a copy in the app repo as `prototype/index.html`.
- Show it in a phone-sized frame, both languages and light/dark if the app has them.
- Tell the user how to review: what to try, which F-numbers are where, and "tell me what to change, add or remove".
- **Loop:** for every round of feedback, change the prototype, republish to the same URL, list what changed (by F-number), and ask again. New features get new F-numbers.
- Leave the loop only on clear approval. Then write down the approved list (F-numbers + any changes agreed in review) in the plan and in memory. That list is the build spec.

## 3. Build the app

Expo (latest SDK) + TypeScript + Expo Router; one codebase for both platforms. Full recipe, folder layout and the lint traps: `references/build.md`.

- Build **only** the approved features, all of them. Match the prototype's flows and wording.
- **A real app has no mock data.** First launch shows empty states and onboarding hints; only defaults (categories, starter accounts) are seeded. The prototype's sample data never goes into the app.
- Pure logic (money, dates, parsing, totals) in `src/lib/` with plain-TS tests (`npm test`), written before the screens that use it.
- Before testing on devices: `npx tsc --noEmit`, `npx expo lint`, `npm test` all clean.

## 4. Icon

Write an icon generator (SVG → PNG with `@resvg/resvg-js`) that outputs every size the app needs: iOS icon, Android adaptive foreground/background/monochrome, splash, favicon. Offer 3 colourways in one preview image; the user picks. Keep the in-app logo in step with it. See `references/build.md` → Icon.

## 5. Test on the iPhone simulator

Setup (Xcode licence, first launch, iOS platform download) and the screen-by-screen checklist: `references/test-ios.md`. Open the simulator panel first so the user can watch, then build with `npx expo run:ios`. Go through every approved feature in both languages and both themes, fix what breaks, re-test. Report with screenshots.

## 6. Test on an Android emulator

Setup (JDK 17, SDK, the user accepts the licences, an AVD) and the checklist: `references/test-android.md`. Android needs its own pass. In 狮熊账本 the same code had four Android-only bugs (switch events, keyboard covering fields, back button behind the lock screen, permissions).

## 7. Repo

The app gets its own repo (not inside this workplace repo), e.g. `~/Documents/<app>`. Commit when the user asks. Ask before creating a public GitHub repo and before adding a licence in their name. If `gh` isn't logged in, create the repo through Claude in Chrome where they're signed in, then push over SSH. `ios/` and `android/` are generated by `npx expo prebuild` and stay git-ignored; native settings live in `app.json` and config plugins.

## 8. Store prep

Everything the stores need, for both: `references/release.md`. In short:
- iOS: bundle id, build number, encryption flag, Release build tested from a fresh install, privacy policy + support page, listing (en + zh), 6.9" screenshots.
- Android: versionCode, release signing from the user's own upload key (never in the repo), `.aab` + a test `.apk`, unneeded permissions blocked, listing + Data safety answers, icon 512, feature graphic, framed 1080×1920 screenshots.
- Screenshots use the prototype-style sample data loaded through the app's own restore, on test devices only, then removed.

## 9. Publish (user's accounts)

The user enrols (Apple Developer Program; Google Play Console), creates keys, and signs in. Then you can upload (Xcode archive / TestFlight; Play closed test). New personal Play accounts need **12 testers for 14 days** in a closed test before production. Ask before every submit or rollout. If Apple enrolment fails, `references/release.md` → "When enrolment fails". Either platform can go first.

## Memory

Keep one project memory per app (`<app>-app.md`): repo path, decisions with dates, approved F-list, current stage, what the user still has to do. Update it at the end of each stage, not only at the end.

## Telling the user

- After each stage: what's now true, with a screenshot or link, and the next gate.
- When blocked on the user (licence, account, key, approval), give the exact command or click path, then stop and wait. Don't work around a gate.
- Plain language. "Built and tested" only when you saw it work on the device.
