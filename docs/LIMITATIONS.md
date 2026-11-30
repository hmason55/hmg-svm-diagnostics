# Known limitations

- The target firmware, standalone HMG-API installation and recovery and factory-camera noninterference remain unverified on the US 2023 IONIQ 5 Limited RWD. A host engine plan verifies the package on a temporary filesystem. It cannot verify the Android install, launcher, app UID access or car behavior.
- Device paths, Binder registration and log hints provide metadata. Camera power, physical transmission, controller processing, Gen5W reception, display and frame delivery remain unknown.
- The app UID may see few useful factory log lines on KitKat. The fixed tag list, permissions, timestamp changes, queue saturation and suspend can reduce coverage. The collector retains the selected tag, timestamp and fixed category.
- Device visibility sampling covers paths discovered at the initial inventory. It can miss new devices and short-lived changes. Confirm the full OEM firmware build under **SW Info**.
- HMG-API vehicle polling is deferred pending parked noninterference validation. The operator uses interactive controls while parked. Speed remains unknown in diagnostic sessions. Use an external timeline for speed or factory-state annotations.
- Wireless export uses local HTTP and a short-lived token. Host tests cover loopback transfer and failure handling. OEM networking, HMG-API restrictions and hotspot client isolation can prevent transfer on the vehicle. The session stays saved if transfer fails. Interrupted sessions remain readable in-app and are ineligible for export.
