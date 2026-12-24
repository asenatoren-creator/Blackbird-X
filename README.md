# BLACKCORE X — Android Mobile Security Lab

Kivy-based defensive diagnostics app for Android devices and networks you own or are authorized to assess.

## Included now
- Device/platform overview and root-binary presence check (does not grant root).
- Private `/24` LAN inventory, probing a small set of common TCP ports only; no credentials, exploits, stealth, or persistence.
- Android feature detection for NFC, Bluetooth/BLE, Wi-Fi, GPS, USB host, and consumer IR.
- Launch Android Wi-Fi, NFC, and Bluetooth settings.
- GPS provider request through Plyer with live coordinate display in the Hardware Lab (runtime permission may be required).
- Explicit short IR test pulse on compatible built-in emitters.
- Recent logcat read attempt (often restricted by Android).
- JSON report export.

## Platform limitations
This is a functional starter project, not a universal exploit suite. Android version, OEM firmware, permissions and physical hardware determine availability. Bluetooth/NFC are currently feature detection + settings shortcuts, not active device discovery/tag reading. USB OTG is feature detection only. GPS now requests the provider and shows live coordinates in the Hardware Lab when a fix is available; on desktop builds and devices without a location fix it reports the request state. Root detection checks for `su`; it does not execute privileged commands. Some system logs are inaccessible to ordinary apps even on rooted devices unless explicitly granted. Consumer IR requires `TRANSMIT_IR` permission and a built-in IR emitter.

No hidden access, credential theft, exploitation of third-party devices, persistence, or data exfiltration is implemented. Network scan is limited to the detected private `/24` subnet and common TCP ports.

## Build APK on Linux
Use Ubuntu 22.04, JDK 17:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install buildozer cython==0.29.36
buildozer -v android debug
```
APK output: `bin/`.

## Build with GitHub Actions
Upload the project to a GitHub repository and push to `main`/`master`, or manually run the workflow. Download artifact `blackcore-x-debug-apk` after success.

## Notes
The APK is not prebuilt in this archive. Android SDK/NDK toolchains are downloaded and configured by Buildozer/GitHub Actions during build. Review runtime permission prompts before granting them.
