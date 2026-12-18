# Farahat Pattern Digitizer V1.3.0 editor audit

Planning only. Baseline is the published V1.2.0 tree at `0ac98a7`, with the Windows packaging and recovery fixes. The local production branch has the same tree. Audit and reproducible evidence live on `v1.3.0-planning`. No application code, production branch, release asset, or customer data was changed for the audit.

## Scope and evidence

Reviewed the application-owned source across the web client, request handlers, photo pipeline, calibration, geometry, storage, exports, validation, desktop launcher, build scripts and tests. The deployed editing path is `web/index.html → web/editor.js + web/native.js + web/main.js → POST /api/save → library.save/record → curves.flatten → geometry.evaluate → validation.validate`. Reviewed the related photo/reference and export paths so changes can be isolated at that boundary.

The test launches V1.2.0 with the existing isolated loopback fixture and disposable data. No workshop files are used. Run it with `python3 tests/audit/editor_v120.py .venv/bin/python` from the checkout. Chromium and Playwright are needed for the audit runner. The assertions describe **baseline observations** and deliberately expect current defects. They must be superseded by corrected-behavior assertions during implementation. See [interaction recording](evidence/v130-audit/editor-v120.log), [existing browser tests](evidence/v130-audit/browser-baseline.log) and [Python regression tests](evidence/v130-audit/python-baseline.log).

## Editor control inventory

“Mapped” means a code path was inspected. “Observed” means an actual condition was exercised on the baseline. Unsupported additions are documented separately. All left tool buttons call `tool(k)`, which selects a mode, clears the pending click buffer and redraws. `bind()` then dispatches the SVG pointer event to the modes in the table.

|Visible control|Handler and geometry effect|Baseline status|
|---|---|---|
|Move nodes|Hit a `data-node/data-key` knob → `segmentClick` takes a snapshot → pointer moves overwrite anchor or handle coordinate → up saves|Handle drag is exercised by existing browser tests. A click without movement still saves. Pointer cancellation saves a drag. No separate selection mode.|
|Pan|Mode or middle-button down starts `drag.p`. Movement adjusts viewBox origin|Observed. Uses snapped coordinates even for navigation. No scroll-free Space shortcut.|
|Bézier control|Select segment then second click → `segmentClick` replaces outgoing segment with cubic equivalent to a quadratic through the chosen control|Mapped, operates on an existing edge. No free drawing or two-handle input. The status repeats the tooltip, and the pending line shows the chord.|
|Insert node|Click hit stroke → insert click point on a line, or `splitSegment` at midpoint on a curve|Mapped. A click inside the wide stroke is accepted at the cursor position without projection. Can kink a straight edge. Curved insertion disregards clicked position.|
|Delete node|Click a knob on a ring with >3 nodes → replace previous span with straight line and remove clicked node|Mapped. Can discard a curve silently. No feedback on three-node ring.|
|Split at midpoint|`splitSegment` uses half interpolation, arc bulge, De Casteljau cubic split or midpoint-knot B-spline decomposition. Stores parent at new midpoint|Mapped. Existing browser check calls helpers directly and verifies reload. No click-path gate for every type.|
|Join split halves|`joinSegment` validates stored parent and two unchanged halves, restores original span|Mapped and exercised through helper. Merges only exact halves. Rejects modified halves and ring index zero. General join absent.|
|Arc|Edge then sagitta → replace selected span with signed bulge|Mapped. Only an existing segment, max semicircle, no free arc drawing. Rejects zero/excess sagitta with toast. No indication of curved replacement until commit.|
|Length and radius|Click hit stroke → read saved per-segment metric, fallback chord when absent|Mapped. Pending edits can display old values. Fallback chord for a curved segment must not be presented as curve length.|
|V-cut|Straight edge then tip with configured width → splice lip, tip, lip vertices. Backend validates resulting polygon|Mapped. Cut edits actual geometry. Tip can be on either side of edge, and topology is checked on save. No measured live preview.|
|Measure|Two clicks → Euclidean length, signed X/Y and `atan2` in board coordinates|Observed. Both clicks use snap. No standalone three-point angle, saved dimensions, or explicit measurement category.|
|Cutout and Close|Clicks collect vertices; `finishHole()` appends a closed linear ring at ≥3 points|Observed two-point failure is silent. Server rejects invalid/intersecting/outside holes. Enter and Escape absent. No circular hole primitive.|
|Stitch|Two clicks append `STITCH` annotation|Observed. Right-click can become the first input. Repeat continues in the same tool.|
|Notch mark|Two clicks append `NOTCH` annotation|Mapped. A reference mark with a label similar to V-cut. No boundary modification.|
|Direction|Two clicks append `GRAIN` annotation|Mapped. Stored and exported as open line, no arrow or label metadata.|
|Undo / redo|`historyStep` swaps full pattern snapshots, resets viewport via `editor()`, and saves a new revision|Observed viewport reset on Undo. History bounded to 40 operations. New load clears history. A node drag is one snapshot, including no-op or cancelled drags.|
|Fit pattern icon|`fitView()` fits saved exterior polygon AABB plus 40 mm|Mapped. Icon has no title or accessible action name. Bounds are derived from saved flattened exterior, excluding visible annotations and new pending geometry.|
|Board view icon|`fitView(true)` resets to 1500 mm square view|Mapped. No title or accessible action name. Board reset and fit-all are distinct operations.|
|Pattern name|`change(..., false)` edits name on input change|Mapped. Name edit alone keeps review, but history replay resets it unconditionally.|
|Rotate 90° / Mirror|`transform` updates all anchors and handles, flattened rings and annotations; reflection flips bulges|Mapped. Mirror exercised through existing user-interface test. Not entity transforms. Original photo/raw paths retained.|
|Refit tolerance / Replace boundary from raw|`refit` calls `/api/reconstruct` with saved `raw` and fine-feature metadata; applies new cutting boundary|Mapped. Destructive boundary replacement occurs in one click, with history. No explicit preview or confirmation. Existing annotations remain; relationship to a replaced boundary needs checking.|
|Seam width|Numeric change → save `offset` → validated positive whole-pattern Shapely buffer|Mapped. Topology check can reject an offset. No individual-edge policy.|
|V-cut width|Read only by V-cut tip commit. Defaults to 5 mm when workspace is rebuilt|Mapped, input is temporary tool state. Positive width and available chord are checked at commit.|
|Pixel, fitting reference, cut, hole, seam, stitch, direction and notch checkboxes|Toggle output of `paint` and `nativeMarkup`|Mapped. No locking, independent opacity or durable workspace state. Hidden native anchors can still snap. Photo uses separate global opacity.|
|Snap to nodes / Snap 1 mm|Round cursor coordinate to the grid when enabled, then `snapped()` scans all path vertices|Mapped. No typed radius, mode ranking or explicit snap indicator. Uses board mm but conflates viewport and tool input.|
|Photo opacity|Range input changes the SVG image opacity and calls `paint`|Mapped. Default 68%, photo visibility effectively 0–100%. Redraw replaces the image node along with vector geometry.|
|Inspect geometry|`go('quality')` awaits save queue and opens quality if current draft is valid|Observed in existing browser tests. Separate review, count confirmation, original download and history. Export is gated by server.|
|Wheel and middle-button gestures|Wheel anchored using the same snapped converter. Middle button also starts pan|Observed wheel anchor drift with grid snap. Scroll cancels browser default over canvas.|

SVG pointer mapping uses inverse `getScreenCTM()`. That conversion already handles scaling and the SVG's letterboxing and should be retained for raw device coordinates. The geometry is in mm and does not reflect when the interface switches to RTL. The hidden width-12-stroke targets, array indexes carried in data attributes and wholesale `innerHTML` replacement make hits depend on render order and transient SVG nodes. Stroke tolerance is estimated from the larger viewBox-to-client ratio. Baseline example at 1366×768 gave an 802×698 CSS-pixel drawing area with substantial space allocated to both navigation and inspector. The displayed texture is a CSS 20-pixel grid, distinct from 1 mm snap. The zoom display is relative to board width, rather than a device-independent definition agreed for the editor.

## Defects reproduced

|ID|Reproduction and observed result|Root cause and priority|
|---|---|---|
|D01|Click an anchor in Move without motion. Stored paths are equal, revision increments from 1 to 2.|Pointer down always creates a snapshot. Pointer up commits even unchanged state and clears review. P0.|
|D02|Start a real mouse drag. Inject a browser `pointercancel` to simulate lost input. Changed path persisted as revision 3.|Up and cancel share one commit handler. Live movement mutates the canonical paths before checks. P0.|
|D03|Right-click Stitch start, then left-click endpoint. One new stitch is saved.|No primary-button routing or context menu event guard. P0.|
|D04|With one Stitch point, press Escape or Enter. Input remains pending.|No editor key-routing or cancel/confirm handler. P0.|
|D05|Between Stitch clicks, move the mouse. SVG markup has no next segment preview.|Pointer move updates coordinates then returns without drag. Only accepted points render. P1.|
|D06|Place two cutout points and click Close. Pending points remain and no feedback is presented.|Guard in `finishHole` silently returns. P1.|
|D07|Pan and then Undo after an edit. View jumps to fit.|History calls full `editor()` and resets view and controls. P1.|
|D08|Enable grid snap, wheel at a noninteger cursor position. Largest axis drift was 0.019320 mm for this step.|Wheel pivot is snapped instead of using raw board coordinates. Test provides controlled subpixel wheel coordinates. P1.|

Switching from cutout to ruler cleared pending input as designed. The existing tool measured a real two-click distance. Arabic mode reloaded with RTL, and the original browser suite exercised the Arabic fine-feature review gate. These observations separate repeatable defects from the owner's workflow report. The owner’s install and launch are reported, while their cursor, DPI, Chromium version and specific failing sequences are unknown.

### Additional code findings and coverage gaps

- **Explaining workflow versus adding functionality.** There is no free line/polyline, rectangle, polygon, circle, scratch pattern, arbitrary rotation, entity selection, typed coordinates, trim, extend, general join, arbitrary split, U-notch, edge seam or true snapping suite. Mode names obscure the difference between editing a cut edge and adding an annotation. Several requested dataset fields already exist. Pattern code, structured filters and duplicate detection are absent.
- **Preservation risks.** Hit-click Insert can kink a line, and Delete can replace curved spans with a chord. Refit is asynchronous and can race another edit on the same object. Tool switches clear `curve/pending` but do not own `drag`; pointer capture also has no explicit `lostpointercapture` rollback. Multiple pointers use the same mutable drag state. These are source findings for new tests, independent of the eight observed defects.
- **Persistence risks.** The save chain serializes whole-document snapshots but lacks an expected-version check. It draws editable changes first and marks an invalid response afterward. Conditional revision rehydration prevents some stale redraws but does not make the full transaction atomic. Language reload can discard pending work. Browser history, reload, concurrent tabs and interrupted writes need explicit tests.
- **Performance risks.** Every drag frame rebuilds all visible SVG elements, metrics markup and image element. Snap scans every node. Full-document cloning and DB polygon, deviation and seam calculations run on commits. There is no measured large-scene interaction improvement in this audit. Look for DOM churn and memory growth before introducing an index or alternative renderer.
- **Linux compatibility.** The V1.2.0 launcher uses installed Chromium or another Chromium-family browser with an isolated profile and `--app`, rather than GTK WebKit or a desktop WebView. See `desktop.py`. Chromium 156 headless reproduced the issues. Port fallback is loopback, and origin-specific browser preferences can reset. XFCE window dimensions, scaling, mouse/touchpad behavior, file picker and font rendering still need a real-machine check. Windows Edge app mode, Windows 10 and alternate browser versions also remain acceptance targets.
- **Safety boundary.** Saved DXF uses mm with Y reflection and readback verification. SVG retains native geometry and PDF emits actual-size pages. Keep segmentation, 1500×1500 board, fine-feature review, count checks, source digests, immutable overlays and physical validation separated from the editor. Invalid geometry must be rejected without silent polygon repair.

## Sequence and priorities

First fix deterministic pointer routing, cancel/no-op behavior, selection and validated command ownership. Next separate preview and persistence, then make existing tools discoverable and test their real input paths. Add new entities and upholstery operations only after compatible serialization and export oracles pass. Quantify scene performance before selecting a more complex rendering strategy. See [architecture](ARCHITECTURE-V130.md) and [phased acceptance plan](IMPLEMENTATION-PLAN-V130.md).
