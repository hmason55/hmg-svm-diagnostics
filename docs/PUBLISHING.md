# Private builds and installation

The native mod is `svm-diagnostics`. Its APK package stays `gen5w.svm.diagnostics`. Keep `VERSION`, `svm-diagnostics/mod.json` and the Gradle APK version aligned. If publication is separately authorized, use the matching `v<VERSION>` tag. Historical NEMESIS releases retain their existing assets and identities.

## Local build and signing

Run the [build checks](../README.md#build-and-verify) first. The following commands use a POSIX shell and work with an off-repository signing directory. On PowerShell, set the same environment variables using `$env:` and use the path printed by `python tools/fetch_hmgapi_sdk.py` for the SDK directory.

Create the HMG-API author key and Android keystore once. If you already have the Android signing key for this app, reuse it when preserving an installed APK and its data. Back up the keystore, author key and author public key privately. Skip key generation on subsequent builds.

```sh
sdk=$(python -c 'from tools.fetch_hmgapi_sdk import sdk_path; print(sdk_path())')
keys="$HOME/.local/share/svm-diagnostics-keys"
umask 077
mkdir -p "$keys"
java -cp "$sdk/lib/hmgapi-engine.jar" hmgapi.engine.Signing keygen "$keys/author.key"
keytool -genkeypair -storetype JKS -keystore "$keys/svm.jks" -alias svm \
  -keyalg RSA -keysize 2048 -validity 10000 -dname 'CN=SVM Diagnostics'
```

Load `SVM_STORE_PASSWORD` and `SVM_KEY_PASSWORD` from your credential store into the build environment before running Gradle. Keep shell tracing off and credentials outside the repository.

```sh
export SVM_KEYSTORE="$keys/svm.jks" SVM_KEY_ALIAS=svm
gradle --no-daemon :app:assembleRelease
python -m tools.build_package app/build/outputs/apk/release/app-release.apk \
  --release --key "$keys/author.key"
```

The builder checks the Android package, launcher, version, min and target API, ABI neutrality, bundled HMG-API client and KitKat v1 APK signature. On Linux, the builder packages the mod using the pinned SDK’s `mkmodpkg.sh`. On Windows, it assembles the same member layout using the SDK’s Java signer. Both paths verify the signed payload. The outputs are `dist/svm-diagnostics-<VERSION>.zip` and `dist/SHA256SUMS`. Add `--host-test` on Linux to exercise SDK install, plan and removal against a temporary head-unit directory. The host test uses the SDK engine and runs no Android Package Manager. The SDK 1.1.0 Windows host engine can fail during removal when replacing an existing generated state file.

On a private repository, **Build signed HMG-API test artifact** can be dispatched on `main`. Store Base64-encoded copies of the persistent key files in `SVM_KEYSTORE_B64`, `SVM_AUTHOR_KEY_B64` and `SVM_AUTHOR_PUBLIC_KEY_B64`. Set `SVM_STORE_PASSWORD`, `SVM_KEY_ALIAS` and `SVM_KEY_PASSWORD` as repository secrets. Download the ZIP and checksum from the run artifact. Regular CI uses a throwaway author key and a debug APK for validation. It runs the pinned SDK checks directly because the upstream reusable workflow also emits a NEMESIS wrapper.

## USB install or update

1. Confirm the target firmware, standalone HMG-API installation and recovery path through the [vehicle validation prerequisites](VEHICLE-TEST.md). Verify the ZIP against `SHA256SUMS`.
2. Copy the intact signed ZIP into `HMGAPI/updates/` on the USB stick. Open HMG-API and select **Check USB updates**.
3. Select the mod. Review the untrusted-author warning and verify it is the expected signing identity. Stop if HMG-API reports a compatibility mismatch.
4. Review **Apply changes**. Expect the diagnostic APK, launcher entry and five read-only vehicle readings. Apply while parked and restart only if requested. A catalogue entry is unnecessary.

Same-key updates follow the same steps. Use the previous HMG-API author key and Android signing certificate and raise the version for each update. Export completed sessions before removing a prior package or changing signing identity. If a historical NEMESIS package for the same APK is still installed, record its identity and back up its sessions before migrating ownership.

## Optional ADB install and debugging

Use this only with ADB already enabled and supported on the verified, parked unit.

```sh
adb push dist/svm-diagnostics-0.2.0.zip /data/local/tmp/
adb shell hmgapid engine install /data/local/tmp/svm-diagnostics-0.2.0.zip
adb shell hmgapid engine plan
```

After reviewing an acceptable plan, run `adb shell hmgapid engine apply`. Use `adb logcat -d -s SvmDiagnostics:I` for app lifecycle and completion messages. Use **View Summary**, **Photo View** or **Export Session** for the filtered records. Avoid sharing full device buffers or unrelated logs.

Disable the mod with its switch in HMG-API and apply the change. To remove it, export any needed sessions first, then use **Remove** and **Apply changes**. Over supported ADB, use `adb shell hmgapid engine remove svm-diagnostics`, review `adb shell hmgapid engine plan`, then apply. Removing the APK can remove its internal sessions.

- [HMG-API mod installation and same-key updates](https://github.com/Open-HMG/HMG-API/blob/v1.1.0/wiki/Installing-and-removing-mods.md)
- [Pinned SDK and mod manifest reference](https://github.com/Open-HMG/HMG-API/blob/v1.1.0/docs/mod-reference.md)
