# Farahat Pattern Digitizer • 1.0 engineering preview

Local photographic upholstery pattern workflow. Physical accuracy is unknown. Do not use as a qualified cutting process. Multi-shot is disabled.

[العربية](docs/arabic.md) • [Acceptance and gaps](docs/acceptance.md) • [Physical validation](docs/validation.md) • [API](docs/api.md) • [Architecture](docs/architecture.md) • [Dependencies](docs/dependencies.txt)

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
2. For real work print and measure [the preliminary board](releases/board.pdf). Follow [the protocol](docs/validation.md) before scanning. Save actual dimensions in Calibration board and create a named lens profile. The board is fixed at 1500 mm square. Keep paper strictly within the 115 mm margin, separated and flat.
3. Import an original still using New digitization. For phone transfer use the same trusted private network, enter the laptop IPv4 from ipconfig or hostname -I, choose QR, scan it and upload originals. Allow private network TCP 8732 only when needed. Revoke the link after transfer. If client isolation blocks the connection, transfer files locally. No phone is required.
4. Check Image processing. Resolve warnings. Retake clipped, overlapping or poorly lit shots. Use Correct mask only for visible regions. Trace new copies creates new library entries. In the editor use wheel zoom, pan, move, insert, delete or select a segment and place a quadratic control. The result is a polyline. Compare orange extracted edges with teal edits. Red rings mark sampled editable vertices exceeding tolerance. Adjust opacity to inspect. Use two clicks for measurements and reference lines. Finish a cutout with Close. Refit replaces edited boundaries. Wait for Saved.
5. Open Quality inspection for metadata, measurements, archive, duplicates and versions. Enter independent axis-aligned extents and a preselected limit in mm. Export the saved pattern or select several in the library and open Export center. Multi-selection creates a ZIP. DXF Y is reflected to Cartesian orientation. PDF uses actual size. Disable printer fitting and check the ruler. PNG is a raster preview.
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
    python stress.py
    python benchmark.py

The last command uses Linux resource counters. Print tests use Poppler pdfinfo and pdftoppm. Regenerate tests/target.png from releases/board.pdf using pdftoppm -singlefile -scale-to 3000 -gray releases/board.pdf target and crop the PGM to its top-left 3000 square with OpenCV. A separate Python interpreter with Playwright and Chromium can execute the browser test with python3 tests/run_browser.py .venv/bin/python (override CHROMIUM to set executable). This uses temporary storage and loopback ports 18731 and 18732. See evidence/ for actual runs.
