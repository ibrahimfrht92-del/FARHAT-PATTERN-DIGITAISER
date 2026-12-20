# فرحات لرقمنة الاسطمبات — V1.3.2 التجريبي

الإصدار مبني من `c49567016ff328d1cfaec60220b2575257e35526` على فرع `feature/v1.3.2-foundation`.

## التغييرات منذ V1.3.1

- رسم هندسي مستقل بالمليمتر والسنتيمتر والإنش مع مساطر وشبكة بإحداثيات الرسم وبدل خياطة بالوحدة المعروضة.
- تحديد مقاسات رسم الصورة مع معاينة التحويل وتأكيد تغيير النسب وحفظ مراجعة بنفس معرّف الاسطمبة.
- استخراج تلقائي افتراضي مع تحديد منطقة وفرشاة ومعاينة للتصحيح المساعد. يُحجب تصدير القص للصور مجهولة المقاس.
- إغلاق المضلع عند نقطة البداية في نطاق 10 بكسلات شاشة، ومراجعة سلامة الاسطمبة داخل المحرر، واستئناف الرسم عند الرجوع بين الشاشات داخل الجلسة.

## التثبيت والترقية من V1.3.1

1. في V1.3.1 احفظ الشغل الجاري، واختر **الإعدادات ← تنزيل نسخة احتياطية كاملة**. احتفظ بالملف خارج مجلد بيانات التطبيق وبمثبّت V1.3.1.
2. تحقق من بصمة المثبّت مقابل `SHA256SUMS-v1.3.2.txt`. على Linux استخدم `sha256sum farahat-pattern-digitizer_1.3.2_amd64.deb`. على Windows PowerShell استخدم `Get-FileHash .\Farahat-Pattern-Digitizer-Setup-x64.exe -Algorithm SHA256`.
3. أغلق التطبيق وثبّت V1.3.2 بالحساب نفسه مع الإبقاء على مجلد البيانات. افتح EXE في Windows، أو افتح DEB بمدير الحزم في Linux. بديل التثبيت هو `sudo apt install ./farahat-pattern-digitizer_1.3.2_amd64.deb`. مثبّت Windows غير موقّع.
4. افتح اسطمبة موجودة وتأكد من الصورة الأصلية وسجل المراجعات والإعدادات. على Windows توجد البيانات في `%LOCALAPPDATA%\Farahat Pattern Digitizer`، وعلى Linux في `${XDG_DATA_HOME:-~/.local/share}/farahat-pattern-digitizer`.
5. للرجوع إلى V1.3.1، احفظ نسخة احتياطية منفصلة لشغل V1.3.2، ثم أعد تثبيت V1.3.1 واستعد النسخة المؤرخة قبل الترقية من **Restore library**. يحفظ الاسترجاع المكتبة الحالية في مجلد منفصل لاستعادتها عند الحاجة.

## حدود القبول

اختبارات الإصدار تستخدم صورًا اصطناعية. الاختبار الميداني على اسطمبات الورشة والتحقق من الدقة الفعلية بالمليمتر معلقان. قد تحتاج الصور ضعيفة التباين، أو الشبكات التي تساوي الورق في السطوع، أو الظلال الحادة إلى التصحيح المساعد أو إلى إعادة التصوير. الرسم غير المكتمل يبقى في ذاكرة الجلسة فقط، ويحتاج المستخدم إلى إكماله وحفظه قبل إغلاق التطبيق. اختبار Linux Mint XFCE وWindows 10 على أجهزة فعلية معلق.

## نتائج التنفيذ

سجل البناء https://github.com/ibrahimfrht92-del/FARHAT-PATTERN-DIGITAISER/actions/runs/50567335169

```text
Linux
Ran 47 tests in 36.661s
OK
Windows
Ran 47 tests in 52.682s
OK (skipped=2)
PASS native curve split, exact join, undo, redo, handle drag and reload
PASS flagged V export blocked until explicit fine and contour review
PASS persisted manual review and Arabic warning
PASS phone viewport transfer and processing
JS errors []
PASS synthetic import, editor measurement, mirror autosave, failed dimension check, DXF, RTL navigation, SHA256
PASS cm default, rectangle, repeated changes and both rulers
PASS 5 mm [1260, 510]
PASS 0.5 cm [1260, 510]
PASS 0.5 in [1275.4, 525.4000000000001]
PASS 0.75 in [1288.1, 538.0999999999999]
PASS reopen and preference
PASS square units and 10 x 20 mm V notch
PASS saved pixel edits, curve and hole
PASS consent gate, cancel, proportional transform, units, seam and reopen
PASS explicit stretch, vertical length and transformed hole
PASS original restored and advanced references applied to same edited drawing
PASS markerless default, ROI, threshold, brush, preview, new copy and blocked DXF
PASS closure and review at wheel steps 0
PASS closure and review at wheel steps 4
PASS closure and review at wheel steps -3
PASS crossing rejected and marked, draft retained
PASS image review, direct sizing and blocked export
PASS D01 no-motion keeps revision and D02 pointercancel/Escape discard drag
PASS D03 context menu, D04 keyboard cancellation and safe switching, D05 live stitch preview and all three markings
PASS two-point measurement and segment length are in mm and do not save
PASS D06 incomplete cutout feedback, Enter confirmation and atomic rejection of a crossed hole
PASS D07 preserves pan through undo/redo; D08 grid snap leaves wheel anchor unchanged
PASS single, additive and box selection keep the saved geometry
PASS insert and remove line node, split and exact join through the UI
PASS Bézier, arc and V-cut preview, commit, numeric checks, undo and redo
PASS rotation, mirror, seam, refit, layer controls, opacity, naming and review round trip
PASS stale editor cannot overwrite a revision saved by another tab
PASS Arabic RTL reload and compact editor at 1024×700
PASS invalid scratch contour remains unsaved; manual rectangle is exact and has no photo provenance
PASS eight native shapes, typed coordinates, mouse preview and placement, and unchanged cut geometry
PASS construction trim, extend, join, close, split, undo/redo, transforms, conversions and Bézier handle drag
PASS reopen, manual review gate, native JSON, and construction excluded from production DXF
PASS Arabic construction controls and cancellation in RTL
PASS invalid scratch contour remains unsaved; manual rectangle is exact and has no photo provenance
PASS endpoint, vertex, midpoint, intersection, centre, nearest, adjustable radius/grid, ortho, Cartesian/relative/polar and angle
PASS per-edge widths and outward direction, no cut change, undo/redo, stale-edge rejection and reopen
PASS native U notch, circular hole, alignment mark, rejected outside cuts and DXF layer readback
PASS mirrored duplicate keeps its guides and original stays reviewed; Arabic RTL precision and upholstery
PASS invalid scratch contour remains unsaved; manual rectangle is exact and has no photo provenance
PASS metadata, combined filters, duplicate hints, retained selections, actual DXF ZIP and batch review gate
PASS real editor help, practice hole/undo/redo/reset, export disabled, customer database byte-identical
PASS mouse-wheel zoom retains scene node identity and handle screen size
PASS Arabic RTL library and help navigation
PASS shortcut activation, preview/cancel, creation, undo, redo, existing help, conflict/reset and text focus
PASS signed engineering ticks, real grid units, independent toggles, Ctrl wheel, Space pan and tool retention
PASS markerless photo, manual homography, independent residuals, automatic outline and review gate
PASS pixel draft in px, reject/restore, export gate and recalibration from original
PASS manual silhouette traced with clicks, saved from original and reopened in Arabic
PASS ambiguous automatic grid detection falls back to selected intersections and explicit cm spacing
Upgrade from V1.3.1 preserved the populated SQLite database, saved settings and source photographs byte for byte
Dedicated Chromium app window opened from installed executable
Closing the dedicated window stopped the backend
Reinstallation preserved the SQLite database byte for byte
PASS Windows x64 installation, bundled runtime, loopback startup, sample processing, 1500 mm board, uninstallation and library retention
PASS Windows x64 V1.3.1 upgrade preserved the populated database, original photo and settings and reopened the pattern
V1.3.1 backup restored. Original photo bytes, calibration settings and both pattern revisions verified.
Existing library retained in a dated folder. Damaged backup left active library intact.
```

