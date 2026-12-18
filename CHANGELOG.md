# 1.0 engineering preview
Initial single-shot implementation. Added 1500 mm preliminary board, held-out marker checks, synthetic fixtures, versioned local editing, acquisition and export. See docs/acceptance.md for the measured errors, incomplete capabilities and release restrictions.

# 1.1 independent audit preview
Adds full-board candidate review, localized marker exclusions, logged one-pixel repairs, native curves, conservative sampling diagnostics, count and evidence checks, a revised preliminary board, and dual-environment tests. Still unqualified for cutting. See docs/audit-v11.md for the failed low-resolution case.

# 1.1.1 fine-feature engineering preview
Adds local intensity measurements for narrow notches, slots, points and holes. Preserves the original pixel chain and anchors supported features through refits. Requires operator review of flagged details before HTTP export. Includes paired trials, source-raster diagnostics and failure logs. The 2 mm notch in a pre-rasterized control still exceeds 1 mm. See docs/fine-features.md.

# 1.2.0 desktop packaging
Adds desktop launch, per-user storage, recovery from V1.1.1 backup files, a bilingual first-run guide and installer build scripts. The desktop launcher owns the dedicated window and loopback server. See docs/desktop-acceptance.md for verified platforms and results.

# 1.3.0 CAD editor acceptance candidate

Adds native construction tools, precision input and snapping, individual straight-edge seam guides, U notches, circular cutouts, alignment marks, structured pattern library fields, bilingual editor help and isolated practice. Existing photo and geometry evidence and review gates are preserved. The native installers have rollback upgrade checks. See docs/desktop-v130-acceptance.md for build and physical validation status.
