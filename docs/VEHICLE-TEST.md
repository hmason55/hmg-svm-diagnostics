# Vehicle validation

Target a US 2023 Hyundai IONIQ 5 Limited RWD equipped with SVM and an Android Gen5W unit. Record exact **General Settings → SW Info**, Android ABI, HMG-API version, mod version and ZIP SHA-256. Keep this identification with the test report. Use the diagnostic controls only while parked.

## Before touching the vehicle

1. Run the Gradle and Python checks, verify the SDK and both signatures, and run the host install, plan and remove checks. Review the plan for the APK and launcher entry.
2. Verify that the exact OEM firmware supports standalone HMG-API and has a confirmed recovery procedure. Keep the install pending until those prerequisites are established.
3. Build with persistent development keys, verify the archive checksum, and follow the [private USB or optional ADB procedure](PUBLISHING.md). Keep normal compatibility checks enabled.

## Parked

1. Establish a baseline for stock reverse and SVM behavior before using the mod. Install and apply while parked. Open the diagnostic launcher entry with the car in P and confirm that the dashboard opens.
2. Run **Scan System**, review inventory and verify that the stock views still open and close normally. Repeat with a short diagnostic session running in the background. Leave the app alone when exercising the factory controls. Stop the validation if stock behavior changes.
3. Stop collection while parked. Open **View Summary** and verify timestamps, sample count, capability errors and separate pipeline evidence states. Check that stopped collection does not grow the session. In the detailed archive, verify that speed remains unknown.
4. For a photo record, open **Photo View** and select **Current feedback** or the saved session. Photograph the numbered pages in order. Include the page number, app build, and session ID in each picture. Share the complete ZIP when a detailed timeline is needed.
5. With normal HMG-API network restrictions in place, connect a second device to the same trusted local network or supported hotspot. Export a completed session on the matching IPv4 interface. Record the interface, reachability and archive results. Close the dialog, leave the foreground, and exercise expiry in separate attempts. Confirm that failed transfers leave the session available for retry. Record unreachable networks without changing firewall, Home Wi-Fi or cellular policy to force access.
6. Reopen the app after a shutdown or interruption. Confirm that collection stays stopped and existing sessions are readable. Document the result of disabling and re-enabling the mod. Back up sessions before testing removal.

## Prerequisite for vehicle polling

Before a later change enables HMG-API vehicle polling, confirm the upstream interface for the exact firmware and record parked noninterference evidence on the target. Include the baseline and results for stock reverse and SVM behavior. The parked checks above cover the metadata-only build.

## Moving observation

After the parked workflow and noninterference checks pass, start a fresh bounded session while parked. A passenger or independent recording system can annotate clock time, externally measured speed and factory UI state. Drive normally in a controlled environment. Let the factory view close at its normal cutoff, record any ordinary rear-view driving and BVM behavior, then park before touching the diagnostic controls.

Use time-synchronized annotations such as:

| Wall time (include time zone) | Speed km/h | Speed source | Factory observation |
| --- | ---: | --- | --- |
| Add observation time | Add measured speed if available | external or unknown | parked baseline, normal SVM closure, ordinary rear view or BVM |

Align the external timeline with `wallStartMs` and `elapsedMs` in the archive. Record the ordinary factory cutoff and whether device visibility, Binder registration or log hints changed. Leave frame continuity and individual camera activity unknown.
