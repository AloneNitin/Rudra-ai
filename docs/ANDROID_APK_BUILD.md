# Rudra Android APK build

The Android application is being introduced alongside the existing Python knowledge-engine prototype.

## Build a debug APK

Requires JDK 17, Android SDK platform 35 and Gradle 8.9:

```bash
gradle :app:assembleDebug
```

The APK is created at `app/build/outputs/apk/debug/app-debug.apk`. GitHub Actions builds and uploads this debug APK as an artifact.

## Single-APK model packaging target

The release design is one installable APK containing the Android app and approved offline model assets. Place the legally redistributable model files in `app/model-assets/` before building the full release. This directory is intentionally ignored by Git so large model binaries and user data are not committed to the source repository.

Run:

```bash
gradle :app:verifyBundledModel
```

The check rejects an empty model-assets folder and model payloads above a 1.35 GB allowance. The final APK target is at most 1.5 GB, leaving roughly 150 MB for the app, inference runtime, tokenizer and archive overhead. The actual APK size must be measured after release assembly; it is not yet available. Keep enough free space for download, installation and Android's temporary extraction.

## Important limitations

- The current Android app is a UI shell. It does not yet run an on-device model or connect to the Python knowledge engine.
- Do not place model weights in Git history. Supply them locally or through a separately reviewed, checksum-verified build input.
- Confirm the exact model revision, licence and redistribution rights before embedding weights in a distributable APK.
- A large sideloadable APK is not the same as a Play Store-ready package; store distribution has separate size and delivery constraints.
- A 6 GB RAM phone may not run a model just because its files fit in the APK. The selected model/runtime must be benchmarked on the actual handset.
