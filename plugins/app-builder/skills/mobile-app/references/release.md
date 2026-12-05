# Store prep and publishing

Reference: 狮熊账本's `store/app-store-listing.md`, `store/google-play-listing.md`, `store/google-play/`, `PRIVACY.md`, `SUPPORT.md`.

## Both stores

- **Version** in `app.json`: `version` (user-visible), `ios.buildNumber` and `android.versionCode` (raise for every upload).
- **IDs**: `ios.bundleIdentifier` and `android.package`, e.g. `com.<handle>.<app>`. They can never change after the first upload.
- **Privacy policy and support page**: Markdown files in the app's public repo work as URLs (GitHub `blob/main/PRIVACY.md`). Check the URL returns 200. Say exactly what happens to data (offline: nothing leaves the phone; speech handled by the OS vendor; passcode in Keychain/Keystore).
- **Listing texts** in every UI language, within the limits:
  - App Store: name 30, subtitle 30, promo 170, keywords 100, description 4000
  - Google Play: name 30, short description 80, full description 4000
- **Screenshot data**: write a backup JSON with plausible data (like the prototype's), push it to the test device, restore it through the app's own Restore, take shots, then uninstall or erase. Never on the user's real device data.

## iOS (App Store)

- `app.json`: `ios.config.usesNonExemptEncryption: false` (if no custom crypto), `infoPlist.CFBundleLocalizations` for each language, `supportsTablet` as decided.
- Release build test: `xcodebuild -configuration Release -sdk iphonesimulator`, fresh install on a big-screen simulator; must start empty.
- Screenshots: 6.9" iPhone, **1320 × 2868**, clean status bar, 3–5 per language.
- App Privacy: "Data Not Collected" if true. Age rating questionnaire. Review notes: no login needed, how to try the main features.
- Needs the user's **Apple Developer Program** membership (US$99/yr), the App Store Connect agreements accepted, and Xcode signed in. Then: create the app record, archive + upload, TestFlight on their phone, and ask before **Submit for Review**.

### When enrolment fails

"Your enrollment could not be completed" means Apple declined to finish it automatically, and no charge was made. Usual causes: legal name not exactly as on the ID; Apple ID region, address and card in different countries; two-factor authentication off. Best fix: the **Apple Developer app** on the iPhone (Account → Enroll Now, scans the ID). If it fails again, contact Apple Developer Support (Membership and Account → Enrollment). Meanwhile Android can go first.

## Android (Google Play)

- **Upload key**: the user creates it (their password) outside the repo:
  `keytool -genkeypair -v -storetype PKCS12 -keystore ~/keys/<app>-upload.jks -alias upload -keyalg RSA -keysize 2048 -validity 10000`
  and puts the path and passwords in `~/.gradle/gradle.properties`. Copy `assets/with-release-signing.js` into the app's `plugins/`, rename the property prefix, and register it in `app.json` plugins. Without the key, release builds fall back to the debug key (fine for testing, rejected by Play).
- **Builds**: `./gradlew bundleRelease` → `.aab` for Play; `./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a,armeabi-v7a` → a ~55 MB `.apk` to install directly (put it in `dist/`, git-ignored). A debug-key APK can't be updated by the Play version later: uninstall first, after a backup.
- **Permissions**: list the release manifest (`android/app/build/intermediates/merged_manifests/release/`) and block what isn't used.
- **Graphics** (`store/google-play/`): icon 512 × 512; feature graphic 1024 × 500; phone screenshots 2–8 per language. Raw emulator shots are 1080 × 2424, which breaks Play's "long side ≤ 2 × short side" rule, so frame them on a 1080 × 1920 canvas with a caption: `scripts/compose-play.js`.
- **Clean status bar** for shots: `adb shell settings put global sysui_demo_allowed 1`, then `am broadcast -a com.android.systemui.demo -e command enter|clock -e hhmm 0941|battery -e level 100|notifications -e visible false`.
- **Play Console forms**: Data safety (often "no data collected"), content rating (IARC), target audience (18+ for money apps), ads: no, financial features declaration for finance apps, app access (no login).
- Needs the user's **Google Play developer account** (US$25 once, ID check takes days). New personal accounts: **closed test with ≥ 12 testers opted in for 14 days in a row** before "Apply for production". Ask before every rollout.
