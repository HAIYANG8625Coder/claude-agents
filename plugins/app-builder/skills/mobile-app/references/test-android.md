# Test on an Android emulator

## One-time setup

```bash
brew install openjdk@17 android-commandlinetools
export JAVA_HOME=/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home   # brew's JDK isn't on PATH
```

The **user** accepts the SDK licences (accepting them is theirs). Give them this one line for a terminal tab, so Java is set in the same command:

```bash
JAVA_HOME=/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home /opt/homebrew/share/android-commandlinetools/cmdline-tools/latest/bin/sdkmanager --sdk_root=$HOME/Library/Android/sdk --licenses
```

It must end with "All SDK package licenses accepted" (check `~/Library/Android/sdk/licenses/`). Commands typed with `!` in the chat box can't answer the y/N prompts.

Then install what the project needs. Read the versions from `node_modules/react-native/gradle/libs.versions.toml` (compileSdk, buildTools, ndk) after `npx expo prebuild --platform android`:

```bash
SM=/opt/homebrew/share/android-commandlinetools/cmdline-tools/latest/bin/sdkmanager
$SM --sdk_root=$HOME/Library/Android/sdk "platform-tools" "emulator" "platforms;android-<compileSdk>" \
  "build-tools;<buildTools>" "ndk;<ndk>" "cmake;3.22.1" "cmdline-tools;latest" \
  "system-images;android-36;google_apis_playstore;arm64-v8a"
SDK=$HOME/Library/Android/sdk
echo no | $SDK/cmdline-tools/latest/bin/avdmanager create avd -n Pixel_9 -k "system-images;android-36;google_apis_playstore;arm64-v8a" -d pixel_9
$SDK/emulator/emulator -avd Pixel_9 -no-snapshot-save -no-audio &     # background
```

Use the SDK's own `avdmanager` (brew's one can't see the SDK folder).

## Run

```bash
export JAVA_HOME=… ANDROID_HOME=$HOME/Library/Android/sdk PATH=$ANDROID_HOME/platform-tools:$PATH
adb wait-for-device; until [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; do sleep 3; done
npx expo run:android --no-bundler      # reuses the running Metro; first build ~4 min
adb reverse tcp:8081 tcp:8081
```

Drive it with adb: `adb shell input tap X Y` (device pixels), `input keyevent BACK|HOME`, `adb exec-out screencap -p > s.png` (scale down with `sips -Z 600` before viewing). Logs: `adb logcat -d | grep ReactNativeJS`.

Read the screen carefully before blaming the app: in 狮熊账本 a "wrong date" was a tap on the wrong calendar column, and a peach ring around the icon was only the launcher's suggestion highlight.

## Checklist

Everything from the iOS checklist, plus the Android-only things:
- **System back button** on every page, on modals, and on the lock screen (it must not move screens behind the lock: `BackHandler` returning `true` while locked)
- **Keyboard**: apps draw edge-to-edge, so the window doesn't shrink. Check that every field stays visible; pad scroll pages by the keyboard height and scroll the focused input into view
- **Switches**: the native `Switch` can fire a stray change when its value is changed from code (app lock turned itself off). Use a plain controlled toggle on Android
- **Date picker dialog** (colours via the datetimepicker plugin in `app.json`)
- **Permission prompts** (mic) and what happens on "Don't allow"
- **Fingerprint** wording instead of Face ID
- **Share sheet** and **file picker** (Downloads)
- **Launcher icon** in the app drawer (adaptive icon, round mask)
- **Release build**: `cd android && ./gradlew assembleRelease`, install fresh, start without Metro, force-stop and reopen (data persists)
- **Permissions in the release manifest**: block what you don't use (`android.blockedPermissions` in `app.json`; Expo adds `SYSTEM_ALERT_WINDOW` and storage by default)

Changes to `app.json` or config plugins need `npx expo prebuild --platform android --clean` and a native rebuild; JS changes reload through Metro.

After shared-code fixes for Android, re-check the same screens on iOS.
