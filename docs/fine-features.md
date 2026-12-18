# Farahat Pattern Digitizer 1.1.1 • fine-feature engineering report

**Synthetic evidence only. No physical cutting qualification.** The board stays at 1500 × 1500 mm. Runtime dependencies, stored source files, calibration and the existing single-shot architecture are unchanged.

[All measured cases and size tables](../evidence/v111/metrics.md) · [Test output](../evidence/v111/tests.txt) · [Browser output](../evidence/v111/browser.txt) · [Physical protocol](validation.md) · [دليل المراجعة](arabic.md)

## Result for the 2 mm opening

The control is 1250 × 500 mm with a 10 mm deep V and one 8 mm hole. Values below are sampled symmetric Hausdorff distances in mm against the designed exterior. The 1 mm limit is unchanged. Every accepted control must also pass depth, opening, tip, hole centre, hole diameter, local boundary, topology and combined boundary checks.

|Input edge in pixels|Independent audit as supplied|Reconstructed 4500 raster before → after|Direct sensor sampling before → after|Measured direct depth / opening|
|---|---:|---:|---:|---:|
|3600|4.944|4.808 → 1.192 fail|1.444 → 0.465 pass|9.572 / 1.988|
|4800|2.101|3.954 → 1.560 fail|1.824 → 0.392 pass|9.679 / 2.028|
|6200|4.521|4.217 → 1.418 fail|0.940 → 0.387 pass|9.806 / 1.990|

The exact independent fixture pixels, subpixel placement and generator were unavailable. The first numerical column is user-supplied context. Local comparisons use the same input bytes for both engines. At 6200 the old filled case split a tip into a second hole. Its combined boundary distance was 1.741 mm, misleadingly smaller than its exterior error of 4.217 mm. In the old directly sampled 6200 case the depth error failed despite a boundary error below 1 mm.

## Where the geometry was lost

* In the reconstructed positive paper fill the last dark centre in the unwarped 4500 raster sits at **8.000 mm**. The apex of the designed V has already disappeared before the camera simulation. Drawing a dark triangle over paper instead retains a centre at 10.000 mm and widens the mouth. Both conventions are logged. Neither binary rendering is a substitute for analytic coverage.
* Perspective interpolation, rectification and the 145 grey-level segmentation threshold attenuate the narrow return. At 3600 the positive fill reached 5.455 mm in the binary chain, 5.164 mm after old normal refinement and 4.784 mm after fitting. The two opposing edge profiles interact near the apex. Sharpening the fit tolerance cannot recover that information.
* With local intensity measurements the corresponding depth is 8.814 mm. The last supported grey row is at 8.815 mm. Blurring can spread a return past the last dark source pixel. This is a measurement of the image signal. There is no basis for extending it to 10 mm. All three fixed-source 2 mm cases are flagged and fail the target. The 4, 8 and 12 mm filled controls meet it at each output size.
* Several individual errors increased within the gate. For example the directly sampled 12 mm control at 3600 changed from 0.587 to 0.622 mm on the combined boundary. The complete tables retain such changes.

## Correction and safeguards

1. Keep the original threshold chain, including any detached islands, in `extracted`. Use a coarse chain only to locate excursions between two near-collinear supports at least 10 mm long. Search opening estimates between 0.25 and 19 mm and apparent depths of 1.6–30 mm. Curved supports, overlapping features and arbitrary sloping ends remain outside the model.
2. Establish an edge-local frame from both flanking half-contrast crossings. Use the lower singular value of the inverse homography at the site, or the minimum of surrounding mapped samples for lens profiles. The rectified raster density and interpolated positions do not confer optical resolution.
3. Integrate local normalized transverse contrast to estimate width and centroid along the interruption. Stop at the first loss of signal. Reject split, discontinuous or poorly supported profiles. A taper cannot extend beyond the last continuous return. Parallel sides require a measured floor. Radial half-contrast crossings for small holes measure 48 directions without imposing circularity. Unsupported candidates remain marked for inspection. Stroke edits bypass automatic feature replacement.
4. Substitution is confined to contiguous local samples with measured flank support. Only a very small intersecting threshold island contained near a continuous taper can be grouped with it. Its original ring index is recorded and the possible separate hole must be inspected. Reject unresolved invalid topology. Preserve the adjusted reference separately in `raw` and retain the measured vertices and small-hole samples through native refits. The editable path remains reversible.
5. Faint interior minima and exterior ridges generate location warnings only. No missing hole or point is drawn from a warning. Ink, noise, shadows and board markings can cause false alarms. A feature without visible contrast can still disappear. Compare every piece with the paper during count confirmation.
6. Every detected fine feature requires an explicit per-version review of both edges and fine details before single or batch export. An extra caution is shown for fewer than five source samples across a feature, openings under 4 mm or depth over three times the opening. These conservative triggers are review policy, not universal resolution specifications. Unresolved, limited and fragmented cases cannot receive full physical sign-off. Retake doubtful photographs. Old records require reprocessing to obtain new diagnostics.

## Size limits and evidence

The main sweep varies eight camera poses and feature positions. The table gives the smallest tested size in mm for which every returned view and every larger main-sweep size met all applicable 1 mm checks. Local sampling ranges combine sites. The detailed report separates each feature family. These are conditional synthetic observations. They do not establish a general optical cutoff or a safe workshop minimum.

|Image edge|Effective source px/mm|Returned views|V opening|Slot width|Acute point base|Hole diameter|
|---|---:|---:|---:|---:|---:|---:|
|3600|1.564–1.853|8/8|1.5|1|1.5|1.5|
|4800|2.085–2.470|8/8|1|1|1|1|
|6200|2.693–3.190|7/8|1|1|1|1|

At 6200 a bright pixel at the board edge caused rejection in pose 7 on both engines. The clipping safeguard remains active. An eight-of-eight minimum at this setting has not been established. In the main sweep 19/24 frames passed all 32 features, four returned frames failed individual 1 mm details and one frame was rejected. Before the change 22/24 were rejected, mainly for retraced acute points, and the remaining two failed geometry checks. Separate 0.5 and 0.75 mm controls yielded only one fully passing frame out of 24. Submillimetre resolution is unsupported. The 2600 legacy control also remains outside the target. See [acceptance](../evidence/v111/acceptance.jsonl) and [stress](../evidence/v111/stress.txt).

## Reproduction and interpretation

The pinned Debian run used Python 3.12.14, OpenCV 5.1.0, NumPy 2.5.5, Shapely 2.2.0 and GEOS 3.14.1. The original 32 tests passed on the V1.1 baseline. The new suite includes all 32 plus 11 feature regressions. Chromium checks the review gate, saved Arabic review and mobile transfer on loopback. Physical phones, printing, Windows and Mint were not tested for this release.

Run from the project root in the pinned environment. The paired comparison uses the bundled baseline logs. To regenerate the baseline from the Git repository, export tag `v1.1.1-base` (05652a5) to an empty directory, copy only `fine_trials.py` into that tree, run each suite there with the same interpreter and save the output as the corresponding before file. Every pair must match on the SHA-256 of the raw camera frame.

    python -m unittest -v
    sh run_fine.sh
    python fine_report.py

On Windows, run `python fine_trials.py sensor` and repeat for `small`, `fill`, `cut` and `direct`. Redirect each to its corresponding `evidence/v111/after-SUITE.jsonl` file in UTF-8. The renderer projects analytic silhouettes and integrates 8 × 8 subpixel coverage per boundary pixel directly in the sensor plane. It adds a 0.55 px Gaussian blur and seeded integer noise from −2 to +2. The board artwork is rasterized separately. The analytic shapes do not inherit the 4500 source limit. No nominal feature dimensions are passed to the extraction engine.

The scorer clips local edge profiles at ±13 mm, measures depth relative to the interpolated adjoining edge and estimates the mouth from widths over the first 0.5–3 mm. Tips use Euclidean error in the board frame. For slots, the floor centre uses the two walls 0.5 mm above the deepest point. Holes use centre and both axial extents. Sampled symmetric Hausdorff comparisons use Shapely densification 0.125 and a 360-segment reference circle. Rejections and missing measurements count as failures. Values are compared before rounding. A sampled deviation is not a mathematical bound on the continuous curve.

The logs include earlier development failures. A shared floor exclusion window truncated two taper cases. Separate support windows fixed both. The review API test initially omitted its rectified asset, which the existing restore test correctly rejected. The fixture now writes it. A browser test tried dynamic evaluation blocked by the application's security policy. Waiting for the visible reviewed state fixed the harness. The security policy was retained.
