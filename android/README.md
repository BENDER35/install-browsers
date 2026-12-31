# Android version (APK)

APKs included (same signed debug build, minSdk 33 / targetSdk 34, compatible with Android 13+ including Android 16):
- `apk/CertBrowserInstaller-android13.apk`
- `apk/CertBrowserInstaller-android16.apk`
- `apk/CertBrowserInstaller-android13-16.apk`

## What the app does
1. Asks which browsers you want to install (Chrome, Firefox, Edge, Brave, Chromium) and opens their Play Store pages.
2. If none selected, goes to digital certificate setup.
3. Certificate options: all detected browsers / already installed browser / select certificate file.
4. On Android, certificate installation is handled by the system (KeyChain/Settings). The app opens the system certificate installer / file picker.

## Build from source
Source project: `CertBrowserApp/` (Gradle/Android project).

Manual build (requires Android SDK + build-tools + JDK):
```bash
# with ANDROID_HOME set and build-tools/platforms installed
./gradlew assembleDebug
# or use aapt2/d8/zipalign/apksigner as in the repo build notes
```

## Notes
- Install the APK: allow "install unknown apps" if sideloading.
- For personal certificates (.p12) the system will prompt for password.
- Android 13 = API 33, Android 16 = API 36; this APK targets API 34 with min API 33.
