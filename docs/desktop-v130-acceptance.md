# Farahat Pattern Digitizer V1.3.0 · Acceptance candidate

## Verification

| Area | Result |
|---|---|
| Calibration and geometry | 43 original Python tests ran on Debian and Ubuntu CI. The four pinned acceptance rows match V1.2.0 byte for byte. The board remains 1500 × 1500 mm. |
| Editor and exclusions | Chromium baseline and Phase B/C, D, E and F interaction suites cover editing, undo and redo, storage, DXF, Arabic RTL and recovery of a populated V1.2.0 backup. The current review gates and synthetic fine-feature warnings remain in place. |
| Bilingual catalog | 84 genuine captures, 42 per language, from the frozen application. The evidence ZIP includes the capture manifest, tool reference and test logs. |
| Windows installer | Windows Server 2022 x64 hosted CI verifies clean Inno Setup installation, bundled Python 3.12, loopback, the packaged sample, V1.2.0 upgrade and uninstall with the user library retained. The Windows regression suite skips two Poppler checks that run under Linux. |
| Linux installer | Ubuntu 24.04 hosted build plus offline Debian 13 install, Chromium application-window shutdown, synthetic processing, DXF/SVG/PDF/PNG, backup, V1.2.0 upgrade, reinstall and purge with the user database preserved. |
| Measured resources | The verified Linux smoke run shows loopback readiness in 0.419–0.456 seconds with port fallback and peak server RSS about 205–209 MiB under the smoke workload. The measurement excludes Chromium. |
| Physical validation | Pending. The retained 2600 px synthetic result includes 1.042 mm maximum boundary deviation for one piece. Workshop camera, board, paper, printer and cutting acceptance still require the physical protocol. |

The Windows installer is unsigned. The actual Windows 10 and Linux Mint 22 XFCE machines, graphical Mint installer, and a real phone on workshop Wi-Fi remain unverified. The supplied catalog shows demonstrated cases. Full per-tool lifecycle coverage across both target systems remains pending. V1.2.0 stays available as the rollback release.

## Build and use

1. For a source run, install pinned dependencies with `python -m pip install -r requirements.txt` under x64 CPython 3.12, then run `python desktop.py`. See the [bilingual installer guide](desktop-install.md) for desktop installation, backup and mobile connection.
2. To reproduce native packages, install the build pins with `python -m pip install -r requirements.txt -r packaging/requirements-build.txt`. Use `sh packaging/build-deb.sh` on Linux or `./packaging/build-windows.ps1` with Inno Setup 6 on Windows.
3. Run the native workflow on the development branch when packaging from CI. The artifact ZIPs contain the installer, checksums and logs. Verify the checksum of the actual installer after extraction.
4. Read [first-pattern workflows](USER-WORKFLOWS.md) and use [physical validation instructions](validation.md) before any qualification decision.

See the [screen inventory](SCREEN-INVENTORY.md), [tool reference](TOOL-REFERENCE.json), [keyboard shortcuts](KEYBOARD-SHORTCUTS.md), [troubleshooting](TROUBLESHOOTING.md) and [known limitations](KNOWN-LIMITATIONS.md).
