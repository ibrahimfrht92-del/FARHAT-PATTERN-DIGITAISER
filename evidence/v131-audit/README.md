# Released V1.3.0 audit evidence

Source checkout and published tag point to `b62b51cf2e788d98ec0268719ef20a9d20d66843`. Python tests used the pinned application environment and temporary data. Chromium browser tests used isolated databases and Chromium 156.0.8078.79. The viewport and import probe used the released DEB extracted into a temporary directory and its desktop binary launched with `--serve-only`. Playwright drove the headless Chromium page at 1366 × 768.

Run Python tests from the checkout using `.venv/bin/python -m unittest discover -v`. Run each editor suite with `python3 tests/audit/editor_bc.py .venv/bin/python` and substitute `editor_d.py`, `editor_e.py` and `editor_f.py` in turn. Set `TMPDIR` to a writable directory on a volume with at least 1.5 GB free for upload tests.

For the viewport probe, extract the verified `farahat-pattern-digitizer_1.3.0_amd64.deb` with `dpkg-deb -x` into an `installed` subdirectory of the temporary audit directory. Run `python3 evidence/v131-audit/viewport-probe.py /path/to/audit-directory` with Playwright available. It creates a disposable application library under that directory and generates its markerless fixture. The probe does not represent native app-window, physical measurement or owner-photo testing.
