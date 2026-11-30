# HMG SVM Diagnostics

SVM Diagnostics is an experimental standalone HMG-API mod for the US 2023 Hyundai IONIQ 5 Limited RWD with Gen5W and Surround View Monitor. It runs as an Android 4.4 (API 19) app under package ID `gen5w.svm.diagnostics`. The target firmware and vehicle compatibility are unverified.

The app records device visibility, Binder registrations and filtered camera-log hints. These observations describe the interfaces visible to the app. Camera activity and SVM frame delivery remain unknown. Collection works without internet access. HMG-API vehicle polling is deferred pending parked noninterference validation.

Scan, configure, start and export while parked. Tap **Start Session** to opt into a foreground Android service that samples approximately every 2 seconds for up to 15 minutes, subject to a 50 MB session limit. Once started, it can run with the dashboard closed. **Photo View** displays current feedback or saved observations for a parked technician to photograph. A completed session can be downloaded over local HTTP while parked.

## Build and verify

Use JDK 17, Gradle 8.10.2, Python 3.12 or newer and Android SDK Platform 35 with Build Tools 35.0.0. Set `ANDROID_HOME` and accept the Android SDK licenses.

```sh
sdkmanager 'platforms;android-35' 'build-tools;35.0.0'
python tools/fetch_hmgapi_sdk.py
gradle --no-daemon :app:testDebugUnitTest :app:lintDebug :app:assembleDebug
python -m unittest discover -s tests -v
```

The SDK downloader checks the official HMG-API 1.1.0 SHA-256 pinned in `hmgapi-sdk.json`. The package builder uses the SDK to sign and verify the mod. See [Private builds and installation](docs/PUBLISHING.md) for persistent signing keys, the native mod ZIP, USB and ADB procedures. Historical NEMESIS packages remain available with their original releases.

- [Architecture and session schema](docs/ARCHITECTURE.md)
- [Diagnostic interface inventory](docs/INTERFACES.md)
- [Vehicle validation](docs/VEHICLE-TEST.md)
- [Known limitations](docs/LIMITATIONS.md)
- [AGPL-3.0-only license](LICENSE)
