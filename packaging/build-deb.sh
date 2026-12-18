#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
version=$(cat VERSION)
[ "$(uname -m)" = x86_64 ] && [ "$(uname -s)" = Linux ]
build_path="$(pwd)/.build"
mkdir -p "$build_path"
stage="$(mktemp -d "$build_path/deb.XXXXXXXX")"
release_dir="$(pwd)/releases"
mkdir -p "$release_dir" "$stage/DEBIAN" "$stage/opt/farahat-pattern-digitizer"
if [ "${1:-}" != --frozen ]; then python packaging/freeze.py; fi
test -x "$build_path/dist/FarahatPatternDigitizer/FarahatPatternDigitizer"
cp -a "$build_path/dist/FarahatPatternDigitizer/." "$stage/opt/farahat-pattern-digitizer/"
install -Dm644 packaging/farahat-pattern-digitizer.desktop "$stage/usr/share/applications/farahat-pattern-digitizer.desktop"
install -Dm644 packaging/farahat-restore.desktop "$stage/usr/share/applications/farahat-restore.desktop"
install -Dm644 packaging/icon.png "$stage/usr/share/icons/hicolor/256x256/apps/farahat-pattern-digitizer.png"
install -Dm644 docs/desktop-install.md "$stage/usr/share/doc/farahat-pattern-digitizer/desktop-install.md"
install -Dm644 packaging/licenses.md "$stage/usr/share/doc/farahat-pattern-digitizer/copyright"
# Query imported GLIBC versions. A higher floor cannot run on Mint 22.
glibc=$(find "$stage/opt" -type f -exec readelf --version-info {} + 2>/dev/null |
    awk '/Name: GLIBC_[0-9]/ {for(i=1;i<=NF;i++) if ($i ~ /^GLIBC_[0-9]/) print substr($i,7)}' |
    sort -V | tail -1)
[ -n "$glibc" ]
echo "Highest imported GLIBC version $glibc"
if dpkg --compare-versions "$glibc" gt 2.39; then
    echo "Runtime requires GLIBC $glibc. Rebuild with Ubuntu 24.04 or Mint 22."
    exit 1
fi
cat > "$stage/DEBIAN/control" <<EOF
Package: farahat-pattern-digitizer
Version: $version
Architecture: amd64
Maintainer: Farahat Pattern Digitizer project
Section: graphics
Priority: optional
Installed-Size: $(du -sk "$stage" | cut -f1)
Depends: libc6 (>= $glibc), libgcc-s1, libstdc++6, libx11-6, libxext6, libxrender1, libxft2, libfontconfig1, libfreetype6, zlib1g, chromium | google-chrome-stable | microsoft-edge-stable, zenity
Description: Local desktop application for upholstery pattern digitization
 Calibrate photographs, edit measured patterns and export workshop files.
 The Python runtime is bundled. The app runs in a local browser window.
EOF
chmod -R go+rX "$stage"
chmod 0755 "$stage" "$stage/DEBIAN"
package=farahat-pattern-digitizer_${version}_amd64.deb
dpkg-deb --root-owner-group -Zgzip -z3 --build "$stage" "$build_path/$package.tmp"
mv "$build_path/$package.tmp" "$release_dir/$package"
