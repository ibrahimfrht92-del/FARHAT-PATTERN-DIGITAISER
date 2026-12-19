# Farahat Pattern Digitizer V1.3.1 prerelease evidence

## Installation and rollback

1. In V1.2.0 or V1.3.0, close any unsaved operations and use **Settings → Download full backup**. Keep the backup outside the application's data directory. Retain the matching previous installer from its GitHub release.
2. Verify the new files with `SHA256SUMS-v1.3.1.txt`. On Linux, run `sha256sum -c SHA256SUMS-v1.3.1.txt` in the download directory. On Windows PowerShell, run `Get-FileHash .\Farahat-Pattern-Digitizer-Setup-x64.exe -Algorithm SHA256` and compare with the corresponding line. The Windows installer is unsigned.
3. Quit the previous desktop window. On Windows run the new EXE. On Linux use the graphical package installer or `sudo apt install ./farahat-pattern-digitizer_1.3.1_amd64.deb`. Check the version and reopen a known piece. Confirm the original photo and its revision history remain accessible.
4. To roll back, first back up V1.3.1 work separately. Close and remove the new application without deleting its data directory. Reinstall the previous version, then restore the backup made with that version before upgrading. The Windows installer provides **Restore library** and Linux provides **Farahat Pattern Digitizer — Restore library**. Keep the V1.3.1 backup for reopening with V1.3.1. In particular, old versions predate the export safeguards for pixel drafts and should not open a database containing them.

On Windows the per-user data is under `%LOCALAPPDATA%\Farahat Pattern Digitizer`. On Linux it is under `${XDG_DATA_HOME:-~/.local/share}/farahat-pattern-digitizer`. The desktop restore command validates the backup and keeps the prior library in a recoverable directory.

## Digitization and training

- **ArUco** remains the default for the existing 1500 × 1500 mm board. If markers are missing, keep the same upload and choose a fallback from its job row.
- **Grid** needs a known pitch and explicit units. Suggestions are limited to regular, near-axis-aligned grids. Use manual intersections if the result is ambiguous. Enter grid columns and rows in grid-step coordinates and add independent measured checkpoints.
- **Manual** accepts measured image-to-world correspondences. Enter known workspace width and height, place at least four points spread around the workspace and at least two independent checks. The rectangle helper assigns the first four clicked corners top-left clockwise. Use the wheel to zoom and the middle button to pan while placing points.
- **Scale only** is for an already rectified image with aligned axes and known distances. It uses one isotropic scale and a translation. It does not remove perspective or lens distortion.
- **Free image** keeps pixel units. Automatic extraction is preferred. Use the manual pixel outline for a failed or ambiguous silhouette. The saved pixel draft and original photo remain accessible. Recalibrating runs extraction again from the source and creates a linked calibrated candidate. Edits to pixel contours do not automatically carry across a new image transform. Review the calibrated result before export.
- The preview grid is defined in the document's units, not by monitor pixel size. When zoomed out, visible grid lines may use a multiple of the configured spacing to stay readable. Snap spacing remains the entered value. Enable **Drag guides from rulers** before dragging guides. Press F1 in the drawing area for the existing contextual help and shortcut settings.
- The review screen can archive an extracted candidate as rejected and restore it for a new review. Retain original image evidence when correcting a mask. Separate accepted cuts from annotations. V1.4 retains DXF and other supported 2D imports on its roadmap.

## Test scope

The evidence ZIP contains real Chromium interactions, editor and calibration tests, image manifests, the live tool registry and native build and smoke logs. The Python suite contains the original 43 tests plus four alternative-calibration tests. The ArUco acceptance output was compared byte for byte against V1.3.0. Both legacy backup fixtures recovered their photo bytes and revision history. The performance fixture uses headless Chromium and one 8 GiB Cloud environment. See [the measured benchmark](../evidence/v131/F-performance.json) for fixture sizes and the peak child RSS measurement. This memory figure is not the combined resident size of all processes or a maximum for larger images.

The actual owner's original markerless cutting-mat photograph was unavailable. Published evidence uses synthetic images and practice geometry. Automatic grid suggestions and fine-feature behavior still need workshop acceptance. Actual Linux Mint XFCE and Windows 10 x64 device tests remain pending. The owner's Ctrl + wheel report remains open even though packaged/headless Chromium viewport tests passed. On the Mint device, record Chromium/Edge version, window type, display scale, pointer location and wheel direction. Compare interface and CAD zoom separately over the canvas, the rulers and the inspector, and repeat with a mouse and touchpad if both are used.

Alternative calibration preserves residuals and independent check measurements. It does not establish physical accuracy. Neither this prerelease nor its synthetic ±1 mm check tolerance qualifies a real workflow, material or machine for cutting.
