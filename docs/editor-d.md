# V1.3.0 development · Phase D

The Phase D changes are on `v1.3.0-editor-bc`. They use the existing SVG editor and optional JSON fields in the existing SQLite document format. Opening a V1.2.0 pattern does not rewrite its saved revisions or migrate the database. The new writer can save data types that the V1.2.0 UI cannot edit. For rollback, retain an untouched V1.2.0 library backup.

## Construction drawing

Open **Construction drawing**, choose a shape, and press **Start drawing**. Place points on the canvas or enter absolute X and Y in millimetres and use **Place point**. Line, rectangle, circle, three-point arc, quadratic Bézier and cubic Bézier finish at their required point count. Finish a polyline or polygon with **Finish drawing** or Enter when the canvas has focus. Escape discards pending inputs. For the arc, place start, a point on the arc and end. For a circle, place centre and a point on the circle. Quadratic and cubic inputs include one and two control points respectively. The editor stores arcs as bulges and Béziers as native cubic parameters. The quadratic conversion preserves the exact mathematical curve.

The dashed purple construction layer has per-entity IDs and independent visibility. It does not change the cutting path. In Move nodes, click a construction edge, then expand **Modify construction**. Move uses ΔX/ΔY, rotation and horizontal reflection use the first anchor as pivot, and duplicate uses the supplied ΔX/ΔY. Positive rotation is clockwise in board coordinates. Node and Bézier handle drags preview before commit. Split inserts an exact midpoint on the selected span. Line to curve preserves the straight shape initially and creates editable handles. Curve to line replaces the selected span with its endpoint chord.

Trim and extend accept a single straight construction line and another straight construction segment with a unique intersection on the reference. The endpoint is chosen explicitly. Join accepts directed, open paths with coincident end-to-start points and retains the first selected ID. Close path uses the last-to-first connection and validates the closed result. Transforms, drawing and geometry modifications use the existing revision and undo/redo path. A rejected save retains the previous geometry. Trimming or extending the production contour, arbitrary snapping, edge-specific seam allowances and advanced joins are outside this implementation.

## Manual patterns and exports

From **Pattern library**, choose **New manual pattern**. Give it a name and complete a rectangle, polygon or circle to establish one closed cutting outline. A self-intersecting or degenerate outline cannot create a record. There is no photo, extracted contour or claimed calibration. **Inspect geometry → I reviewed the cutting outline → Save review** unlocks digital export and keeps physical status unverified. Geometry changes invalidate this review. Digitized pattern count checks, fine-feature gates and independent physical procedure remain in force.

Schema 3 JSON includes native construction geometry. DXF, production SVG, PDF and PNG use the cut geometry and existing supported production markings. They omit construction guides. Legacy documents without manual provenance or construction data keep their previous JSON schema. The 1500 × 1500 mm calibration-board design remains the same.

## العربية

- افتح **الرسم الإنشائي** واختر الشكل ثم اضغط **ابدأ الرسم**. حدّد النقاط بالفأرة أو أدخل إحداثيات X وY بالمليمتر. اضغط **إنهاء الرسم** للخط المتعدد أو المضلع، أو Escape للإلغاء.
- في وضع تحريك النقاط، حدّد ضلع الرسم الإنشائي وافتح **تعديل الرسم الإنشائي**. اختر طرف الخط المطلوب قبل القص أو المد. يشترط الوصل تطابق نهاية مسار مفتوح مع بداية المسار الآخر.
- لإنشاء حد قص جديد، اختر **باترون يدوي جديد** من المكتبة وارسم شكلاً مغلقاً صالحاً. راجع حد القص في فحص الجودة قبل التصدير. يحفظ JSON الرسم الإنشائي، وتستبعده ملفات القص. يظل التحقق الميداني معلقاً.

## Evidence and reproduction

- [Phase D UI](../evidence/v130-d/editor-ui.log), [construction screenshot](../evidence/v130-d/phase-d-construction.png) and [storage/restore](../evidence/v130-d/storage.log).
- [Existing browser/mobile](../evidence/v130-d/browser.log), [Phase B/C browser](../evidence/v130-d/editor-bc.log), [43-test suite](../evidence/v130-d/python.log) and [engineering acceptance](../evidence/v130-d/accuracy.jsonl).

Run the UI with `FARAHAT_AUDIT_SCREENSHOTS=evidence/v130-d python3 -u tests/audit/editor_d.py .venv/bin/python` using installed Playwright and Chromium. Run storage verification against a separate checkout or archive of release commit `0ac98a7` with `PYTHONPATH="$PWD" .venv/bin/python tests/audit/phase_d_storage.py PATH_TO_V120_TREE`. Both use disposable files. The tests used Chromium and Linux. Native Windows and Mint XFCE checks and physical workshop validation remain pending.
