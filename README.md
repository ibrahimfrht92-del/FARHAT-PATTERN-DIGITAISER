# Farahat Pattern Digitizer • 1.1.1 fine-feature engineering preview

Local photographic upholstery pattern workflow. Physical accuracy is unknown. Do not use as a qualified cutting process. Multi-shot is disabled.

[العربية](docs/arabic.md) • [V1.1.1 results and limitations](docs/fine-features.md) • [Paired measurements](evidence/v111/metrics.md) • [V1.1 audit and limitations](docs/audit-v11.md) • [V1.0 archive](docs/acceptance.md) • [Physical validation](docs/validation.md) • [API](docs/api.md) • [Architecture](docs/architecture.md) • [Dependencies](docs/dependencies.txt)

## Upgrading from V1.0 or V1.1

Download a backup while idle, stop the old process, and unpack this version into a separate folder. Restore the backup into a fresh data directory as below. Start V1.1.1 against that copy. The schema update adds the counts table. Existing sources, rings and histories remain readable. Keep your previous version and the original backup for rollback. Do not run two versions on the same store. Reprocess original photographs to get the new fine-feature checks. Previously saved boundaries and history are unchanged.

## Installation

Use 64-bit CPython 3.12, an up-to-date browser and a writable local folder. Extract the entire ZIP first. Network access is needed for the initial wheel installation. No CDN, account, network services or GPU are required at runtime.

Windows 10 x64 target, Command Prompt with Python 3.12 and the Python launcher installed

    cd farahat-pattern-digitizer
    install.bat
    start.bat

Linux Mint 22 XFCE target, terminal

    sudo apt update
    sudo apt install python3.12 python3.12-venv
    cd farahat-pattern-digitizer
    sh install.sh
    sh start.sh

Open http://127.0.0.1:8731 in the laptop browser. Keep the terminal running. Stop with Ctrl+C. Later runs require only the start script. Windows and Mint have not been executed in this environment. If an installation fails, verify 64-bit Python 3.12 and wheel availability. Missing DLL errors may require Microsoft's system Visual C++ runtime on Windows. Ensure port 8731 is unused and the data directory is writable. Do not launch two instances against the same store.

## First run

1. Choose Run synthetic sample. This processes tests/sample.png through the actual upload and trace engine. Open one of five pieces. The stored sample uses the selected calibration and threshold, so test with default settings first.
2. For real work print and measure [the revised preliminary board](releases/proposal/board.pdf). Follow [the protocol](docs/validation.md) before scanning. Save actual dimensions in Calibration board and create a named lens profile. The board is fixed at 1500 mm square. Leave 5 mm or more around the board edge and at least 10 mm beyond every white marker square. Keep the sheets separated and flat.
3. Import an original still using New digitization. For phone transfer use the same trusted private network, enter the laptop IPv4 from ipconfig or hostname -I, choose QR, scan it and upload originals. Allow private network TCP 8732 only when needed. Revoke the link after transfer. If client isolation blocks the connection, transfer files locally. No phone is required.
4. Check Image processing. Resolve warnings. Retake clipped, overlapping or poorly lit shots. Use Correct mask only for visible regions. Trace new copies creates new library entries. In the editor use wheel zoom, pan, move, insert, delete or select a segment and place a quadratic control. The result has draggable native controls. Select Split to halve a segment and Join on an unchanged split midpoint to undo the subdivision. Select Length on a segment to see arc length and radius when applicable. V-cut places an actual notch on a line using the width setting and a tip click. Compare the yellow pixel layer, orange fitting reference and teal edits. Red rings mark samples outside tolerance in either direction. Adjust opacity to inspect. Use two clicks for measurements and reference lines. Finish a cutout with Close. Refit replaces edited boundaries. Wait for Saved.
5. Open Quality inspection for metadata, measurements, archive, duplicates and versions. Compare small details against the physical pattern. On flagged pieces verify the hole count, opening, depth and tip, then check both review boxes and save. If uncertain, retake the photograph. An acknowledgement only permits export. Check the full-board overlay. Enter the actual piece count and confirm that the pieces are separate before exporting. If counts differ, inspect unresolved marks and retake the photograph. Enter independent axis-aligned extents and a preselected limit in mm. Export the saved pattern or select several in the library and open Export center. Multi-selection creates a ZIP. DXF Y is reflected to Cartesian orientation. PDF uses actual size. Disable printer fitting and check the ruler. PNG is a raster preview.
6. Back up through Settings while idle. Protect the ZIP like the source photos. To restore a trusted archive, stop the server, place the ZIP next to library.py and run one of the following in a fresh terminal. The destination must be absent.

Linux

    .venv/bin/python library.py farahat.zip recovered
    FARAHAT_DATA=recovered sh start.sh

Windows Command Prompt

    .venv\Scripts\python.exe library.py farahat.zip recovered
    set FARAHAT_DATA=recovered
    start.bat

The environment variable sets the data folder. No automatic .env loader. Default storage/ holds SQLite, original bytes and raster assets. Keep the previous store until the recovered data is checked.

## Reproduction

In the activated virtual environment run the following from the repository root.

    python calibration.py
    python synthetic.py
    python -m unittest -v
    sh run_fine.sh
    python stress.py
    python benchmark.py
    python acceptance.py
    sh run_audit.sh .venv/bin/python evidence/recheck

The audit script and benchmarks use Linux resource counters. Check the failed arrays in accuracy.jsonl independently of the software tests. The 2600-pixel stress case exceeds the 1 mm target. Print tests use Poppler pdfinfo and pdftoppm. The V1.0 files remain frozen. calibration.py generates releases/proposal and synthetic.py writes tests/sample-v11.png. To reproduce the old target in a scratch directory use releases/board.pdf using pdftoppm -singlefile -scale-to 3000 -gray releases/board.pdf target and crop the PGM to its top-left 3000 square with OpenCV. A separate Python interpreter with Playwright and Chromium can execute the browser test with python3 tests/run_browser.py .venv/bin/python (override CHROMIUM to set executable). This uses temporary storage and loopback ports 18731 and 18732. See evidence/ for actual runs.

## Desktop edition 1.2.0

Install the platform package and launch from the application menu or desktop shortcut. The desktop edition uses a dedicated Chromium-family browser window, with processing in its own loopback backend. See the bilingual [desktop guide](docs/desktop-install.md) and [deployment acceptance report](docs/desktop-acceptance.md). Source launch remains available for development.
