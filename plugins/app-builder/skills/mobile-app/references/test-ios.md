# Test on the iPhone simulator

## One-time setup (the user runs the sudo / licence steps)

```bash
sudo xcodebuild -license accept          # user: accepting Apple's licence is theirs
sudo xcodebuild -runFirstLaunch          # user
xcodebuild -downloadPlatform iOS         # ~8 GB, can run in a terminal tab
brew install cocoapods
```

Check with `xcodebuild -license check` and `xcrun simctl list devices`.

## Run

1. Open the simulator panel first (`mcp__Claude_Code_iOS_Simulator__control` action `attach`) so the user watches the build land.
2. `npx expo run:ios` (first build ~5–10 min, run it in the background). Afterwards `npx expo start` is enough for JS changes; keep one Metro running and don't start a second.
3. Drive the app with the simulator tool (tap / text / screenshot). Wait for each screen before the next tap. Fast tap chains land on the wrong screen.

## Checklist (every approved F-feature)

- Fresh install: empty state, onboarding hint, defaults only
- Each add / edit / delete flow; totals and charts update
- Every tab, modal, pushed page, back gesture
- Keyboard: every text field visible while typing
- Both languages, both themes (incl. status bar colour in dark mode)
- Voice (if any): permission prompts, parse the example sentences
- App lock (if any): set passcode, background → locked, unlock, wrong code
- Export / share sheet, backup → restore round trip
- Long names and big numbers; charts with one value and with none
- Release build from a fresh install (`-configuration Release`): starts clean, no dev menu

Fix, re-run the checks (`tsc`, lint, tests), re-test the screen, then report with screenshots.

## Useful

- Screenshots: `xcrun simctl io <udid> screenshot out.png`; clean status bar for store shots: `xcrun simctl status_bar <udid> override --time 9:41 --batteryLevel 100 --cellularBars 4 --wifiBars 3` (clear it afterwards).
- App data: `xcrun simctl get_app_container <udid> <bundle id> data` → `Documents/SQLite/<db>`. The path changes on reinstall.
- Never guess a passcode the user set. If they're locked out of a test build, reset the setting in the test database and say so.
