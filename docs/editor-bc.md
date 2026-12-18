# V1.3.0 development · Phases B and C

Baseline is the published V1.2.0 tree at `0ac98a7`. The approved planning material is at `d03d1e4`. All editor changes are on `v1.3.0-editor-bc`. The V1.2.0 installer, repository release tag and production branches remain available for rollback.

## Corrections

|Audit defect|Editor behavior|
|---|---|
|D01 · Click created an identical saved revision|A handle gesture starts with a preview. A movement threshold and a coordinate comparison suppress no-op saves.|
|D02 · Pointer cancellation saved dragged geometry|Pointer cancellation, lost capture and Escape discard preview state. A valid pointer release proposes one edit.|
|D03 · Right-click supplied a tool input|Only a completed primary click supplies tool input. Right-click shows Cancel and Fit pattern actions.|
|D04 · Escape and Enter did nothing|Escape clears the current operation. Enter confirms a cutout when it has enough points. Two-click marks and measurements keep their existing second-click workflow.|
|D05 · No live preview|A separate non-interactive SVG group displays the moving segment, edge replacements, cutout closure and handle-drag preview. SVG overlays do not intercept hits.|
|D06 · Incomplete cutout silently did nothing|Close cutout explains the three-point requirement. Validation rejects intersecting contours, and failed saves restore the accepted revision.|
|D07 · Undo reset the view|Undo and redo keep the current viewport and layer controls. Geometry edits still invalidate review.|
|D08 · Snapping shifted the zoom pivot|Pan and wheel zoom use raw SVG coordinates. Snap applies only to geometry input. Hidden layers are excluded from node snap.|

The compact editor navigation gives the canvas more room. Tool buttons now have bilingual accessible names and active-state announcements. The stitch, reference notch and profile V-cut actions have distinct labels and semantics. Existing line insertion projects onto the selected line. Curved insertion still uses the native midpoint split. Removing a curve junction is rejected so it cannot silently straighten a curve. UI tests also exposed an HTML event-scope collision that left the displayed seam width or pattern name unsaved. Explicit input listeners now commit those fields.

Editor requests provide the expected revision; existing callers remain compatible. An obsolete editor tab cannot overwrite a newer accepted edit through the editor. The existing API, database schema, snapshot format, calibration pipeline and export rules are retained. This branch does not include new drafting tools, a new entity format, physical cutting certification or new installers.

## Verification scope

- [Editor UI log](../evidence/v130-bc/editor-ui.log) covers the eight defect checks, existing tool inputs, invalid cutout rejection, selection, save/reopen and language/layout checks. The script uses a fresh temporary library. It inspects persisted state and drives the editor through Chromium.
- [Browser and mobile smoke log](../evidence/v130-bc/browser.log) exercises existing export review gates and original-photo acquisition locally.
- [Python regression log](../evidence/v130-bc/python.log) reruns the 43 existing tests. [Engineering acceptance JSONL](../evidence/v130-bc/accuracy.jsonl) matches the V1.2.0 control output byte for byte.

Run the UI suite from the repo with `python3 -u tests/audit/editor_bc.py .venv/bin/python` using a Chromium/Playwright environment. Run the original browser suite with `python3 tests/run_browser.py .venv/bin/python`. Both use the same isolated loopback fixture and must run sequentially. Run `.venv/bin/python -m unittest -v` for the original tests.

Chromium tests were executed on Debian. These checks do not establish native Windows or Linux Mint/XFCE behavior or physical cutting accuracy. Further editor panels, advanced snaps, drafting tools and catalog/release packaging belong to later approved gates.

The browser captured [English at 1366×768](../evidence/v130-bc/bc-editor-en.png) and [Arabic RTL at 1024×700](../evidence/v130-bc/bc-editor-ar-compact.png) after the save/reopen scenario on a synthetic sample. Workspace width at 1366×768 was 962 CSS pixels in this run, up from 802 in the same baseline viewport. This is a layout measurement.
