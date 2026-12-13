# Rudra Android APK build

The Android application is being introduced alongside the existing Python knowledge-engine prototype.

## Build a debug APK

Requires JDK 17, Android SDK platform 35 and Gradle 8.9:

```bash
gradle :app:assembleDebug
```

The APK is created at `app/build/outputs/apk/debug/app-debug.apk`. GitHub Actions builds and uploads this debug APK as an artifact.

## Voice system

The Android app uses Android's built-in `SpeechRecognizer` for microphone input and `TextToSpeech` for spoken replies. The interface offers Punjabi (pa-IN), Hindi (hi-IN) and English (en-IN) language selection. Microphone permission is requested only when the user taps Speak. The interface includes stop-listening and stop-speaking controls, recognition error messages, language validation and speech completion status. Voice locale configuration has JVM unit tests. The speech request asks the installed recognition service to prefer offline recognition.

**Offline voice is device-dependent:** `EXTRA_PREFER_OFFLINE` is a preference, not a guarantee. Recognition may still require a supported installed service, network access or a downloaded language pack. TTS requires an installed voice for the selected language. No paid voice API is included. Test all three languages on the target phone before promising offline voice support.

## Single-APK model packaging target

The release design is one installable APK containing the Android app, approved offline model assets and app resources. Place legally redistributable model files in `app/model-assets/` before building the full release. This directory is intentionally ignored by Git so large model binaries and user data are not committed to the source repository.

Run:

```bash
gradle :app:verifyBundledModel
```

The check rejects an empty model-assets folder and model payloads above a 1.35 GB allowance. The final APK target is at most 1.5 GB, leaving roughly 150 MB for the app, inference runtime, tokenizer and archive overhead. The actual APK size must be measured after release assembly; it is not yet available. Keep enough free space for download, installation and Android's temporary extraction.

## Important limitations

- The current Android app is still a UI shell. It does not yet run an on-device model or connect to the Python knowledge engine, so its displayed assistant reply is a placeholder rather than a generated answer.
- Voice capture and TTS are wired to Android system services; they are not bundled speech recognition/acoustic models. The app requests microphone access only after the user taps the voice-input control.
- Do not place model weights in Git history. Supply them locally or through a separately reviewed, checksum-verified build input.
- Confirm the exact model revision, licence and redistribution rights before embedding weights in a distributable APK.
- A large sideloadable APK is not the same as a Play Store-ready package; store distribution has separate size and delivery constraints.
- A 6 GB RAM phone may not run a model just because its files fit in the APK. The selected model/runtime must be benchmarked on the actual handset.

## Local model integration groundwork

The Android source now defines a `LocalInferenceEngine` contract and a streaming SHA-256 verifier for a supplied `.gguf` file. The verifier rejects missing files, non-GGUF files, missing/invalid checksums, mismatched checksums and files above the configured 1.35 GB model budget. It streams the hash and does not read the full model into RAM.

This is a security and integration boundary only. **There is not yet a llama.cpp/MediaPipe/ExecuTorch inference backend, tokenizer integration, model download manager, or generated-answer path.** The app must not report a model as loaded until a real backend implements the contract and passes device tests. The checksum must come from a reviewed model manifest; a checksum alone does not establish model licence or safety.
