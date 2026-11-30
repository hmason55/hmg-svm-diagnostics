# Upstream research and diagnostic interface inventory

## Package contract

- The native HMG-API mod declares one Android APK, one launcher activity. The Java APK is built with Gradle for Android API 19. The packager checks the APK and uses the pinned SDK signing tool. [HMG-API mod reference](https://github.com/Open-HMG/HMG-API/blob/v1.1.0/docs/mod-reference.md)
- The APK package ID stays `gen5w.svm.diagnostics`. Historical NEMESIS installers remain available through their original releases.

## Implemented observations

| Source | What is retained | What it can establish |
| --- | --- | --- |
| Allowlisted `getprop` | Android version, incremental build, ABI, platform and hardware tokens | Reported Android build information. Confirm exact OEM SW Info separately |
| `/proc/cpuinfo`, `/proc/meminfo`, `/proc/modules` | Selected CPU fields, memory totals and relevant module names | OS-reported hardware and driver metadata |
| `/proc/pmap` | Relevant reserved region names only | A named region exists. Addresses, sizes and contents are excluded |
| `/dev`, `/sys/class/video4linux` | Matching names and access metadata | Interface presence and sampled visibility for discovered video paths |
| System/vendor library directory listings | Camera, display or GPU library filenames | Library presence |
| `service list`, `service check media.camera` | Camera-related service names and Android service registration status | Binder registration only. No method is called on a camera service |
| `logcat` | Selected camera tag, event time and fixed hint category | A matching log line existed. Camera identity, operating state and frame delivery require independent evidence |

Known relevant names include `android.hardware.RearCamera`, `com.hkmc.micom.pgs`, `/dev/admem`, `rearcamera` and VIOC. Camera tags are candidate filters based on these upstream names and the requested SVM/AVM/BVM scope. Exact OEM log tags and visibility are unverified. Permission failures and missing interfaces are recorded as capability issues. [RearDashcam technical notes](https://github.com/KramerTech/gen5-RearDashcam/blob/main/TECHNICAL.md), [RearCamera binding](https://github.com/KramerTech/gen5-RearDashcam/blob/main/src/dev/skramer/dashcam/RearCam.java), [Reserved-memory implementation](https://github.com/KramerTech/gen5-RearDashcam/blob/main/src/dev/skramer/dashcam/CameraRam.java).

## Excluded observers

HMG-API vehicle polling is deferred pending documentation for the target firmware and parked noninterference validation.

RearDashcam explicitly excludes the IONIQ 5 Limited and other 360° configurations. Its recorder opens the hidden rear camera, owns the capture path, configures direct display and reads a reserved memory ring. Its overlay helper also accesses display registers. These behaviors do not establish an SVM-safe concurrent observer. The diagnostic APK does not open camera/video devices, map frame buffers or display registers, or use factory app hooks. No documented passive frame counter for the target was confirmed. `dumpsys media.camera` and undocumented vendor dumps/Binder methods are excluded because stock app permission and passive OEM behavior have not been established. [RearDashcam supported configurations](https://github.com/KramerTech/gen5-RearDashcam#rear-dashcam-for-gen5w-head-units-without-360-view), [RearDashcam ownership notes](https://github.com/KramerTech/gen5-RearDashcam/blob/main/TECHNICAL.md#reverse-and-the-camera-button), [Display helper source](https://github.com/KramerTech/gen5-RearDashcam/blob/main/native/overlay.c).
