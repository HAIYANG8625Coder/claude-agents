# Build the app

Reference app: `~/Documents/lion-panda` (狮熊账本). When unsure how to do something, look at how it's done there.

## Start

```bash
npx create-expo-app@latest <app> --template default   # in ~/Documents, own repo
cd <app> && npx expo install expo-sqlite expo-localization ...   # only what the features need
```

Use `npx expo install` (not `npm i`) for Expo and React Native libraries, so versions match the SDK. Node comes from Homebrew (`brew install node`) if missing.

## Layout

```
src/app/            screens (Expo Router). (tabs)/ for tab screens; modals and pushed pages beside it
src/components/     shared UI (ui.tsx: Txt, Page, SubPage, Card, Btn, Field, Toggle…), charts, lock
src/lib/            pure logic, no React: types, money, dates, calc, parsers, csv
src/db/             SQLite schema (PRAGMA user_version), defaults, load/save, backup import/export
src/store/          one context: data loaded into memory at start, every change written through to SQLite
src/i18n/           useI18n() → L('中文', 'English'); strings live next to their code
src/constants/      theme colours (light + dark), spacing
tests/              plain-TS tests of src/lib, run with npm test
plugins/            Expo config plugins for native settings (e.g. release signing)
design/icon/        icon generator
prototype/          the approved H5 prototype
store/              store listings, screenshots, graphics
```

`package.json`: `"test": "TZ=<user's zone> npx --yes tsx@4.19.2 tests/logic.test.ts"`. Fix the time zone in tests so date logic is tested the way users see it.

## Rules that saved time

- **Offline data**: `expo-sqlite` sync API (`openDatabaseSync`, `runSync`, `getAllSync`, `withTransactionSync`). Load everything into memory at start; write through on every change. Money as integer cents.
- **No mock data in the app.** Seed only defaults (categories, starter accounts with 0 balance). Empty states and a first-run hint instead.
- **Backup/restore** to a JSON file (`expo-file-system` + `expo-sharing` to save, `expo-document-picker` to restore) with a `format` marker. It's how users move phones, and how you load screenshot data later.
- **Native-only features** (speech recognition, biometrics) need a development build, not Expo Go. Load optional native modules with `requireOptionalNativeModule` so the rest still runs where they're missing.
- **Permissions strings** in `app.json` plugin options (mic, speech, Face ID), in both languages if possible.
- **Platform differences** go in one place each (`Platform.OS === 'ios'` in the component), never scattered.

## React Compiler lint traps

The default template turns on the React Compiler and its lint rules. These came up and are cheaper to avoid up front:
- No `ref.current` reads or writes during render. Create `Animated.Value` with `useState(() => new Animated.Value(0))`.
- No `setState` inside an effect to mirror props/params; derive during render or track "seen" values in state.
- Don't define components inside components (pull `Key` out of `PinPad`).
- Don't reassign variables inside `.map` in render (precompute offsets for charts).

## UI

- Theme hook + colours for light and dark; `Appearance.setColorScheme` for an in-app theme override; set the status bar style from the effective scheme (also in Stack `screenOptions.statusBarStyle`).
- Tabs: `NativeTabs`. Floating buttons must clear the tab bar on both platforms (`BottomTabInset` per platform).
- Charts with `react-native-svg`; leave room for the widest axis label.
- Haptics on key actions; toasts for "Saved".

## Icon

`design/icon/make.js`: draws the mark as SVG and renders PNGs with `@resvg/resvg-js@2.6.2` (`npm i --no-save` inside `design/icon/`):
- `icon.png` 1024 (iOS, full square, no transparency)
- `android-icon-foreground.png` (mark inside the 66% safe zone), `android-icon-background.png` (solid colour), `android-icon-monochrome.png` (themed icons)
- `splash-icon.png`, `favicon.png`

First run renders `preview.png` with 3 colourways side by side. The user picks one; regenerate with it, then `npx expo prebuild` and rebuild. Keep the in-app logo component in step with the generator.

## Checks before any device test

```bash
npx tsc --noEmit
npx expo lint
npm test
```
