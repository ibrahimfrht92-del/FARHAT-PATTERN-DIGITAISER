#!/bin/sh
# Run as container root in the isolated Debian test image, with --network none.
set -eu
binary=/opt/farahat-pattern-digitizer/FarahatPatternDigitizer
version=$(cat /inputs/VERSION)
package=/inputs/farahat-pattern-digitizer_${version}_amd64.deb
useradd -m farahattest
install -d -o farahattest -g farahattest /output /output/user-data
library=/output/user-data/farahat-pattern-digitizer/library/library.db
baseline=/inputs/farahat-pattern-digitizer_${BASELINE_VERSION:-1.3.1}_amd64.deb
run_smoke() {
  runuser -u farahattest -- env XDG_DATA_HOME=/output/user-data python3 /inputs/smoke.py "$binary" /output --version "$1"
}
if [ -f "$baseline" ] && [ "$baseline" != "$package" ]; then
  dpkg -i "$baseline"
  run_smoke "${BASELINE_VERSION:-1.3.1}"
  previous=$(sha256sum "$library" "${library%/*}"/*.photo)
  dpkg -i "$package"
  test "$previous" = "$(sha256sum "$library" "${library%/*}"/*.photo)"
  echo "Upgrade from V${BASELINE_VERSION:-1.3.1} preserved the populated SQLite database, saved settings and source photographs byte for byte"
else
  dpkg -i "$package"
fi
desktop=/usr/share/applications/farahat-pattern-digitizer.desktop
test -r "$desktop"
test -r /usr/share/applications/farahat-restore.desktop
grep -Fx "Exec=$binary" "$desktop"
grep -Fx "Terminal=false" "$desktop"
run_smoke "$version"
# Use a test-only browser wrapper to work with nested container sandbox limits.
install -d /test-bin
cat >/test-bin/chromium <<'WRAPPER'
#!/bin/sh
exec /usr/bin/chromium --no-sandbox "$@"
WRAPPER
chmod 0755 /test-bin/chromium
runuser -u farahattest -- env XDG_DATA_HOME=/output/user-data PATH="/test-bin:$PATH" \
  xvfb-run --auto-servernum --server-args="-screen 0 1440x1000x24" sh -eu -c '
    app="$1"
    "$app" &
    pid=$!
    trap "kill $pid 2>/dev/null || true" EXIT
    wid=$(timeout 30 xdotool search --sync --onlyvisible --name "Farahat Pattern Digitizer" | head -1)
    xdotool getwindowname "$wid"
    echo "Dedicated Chromium app window opened from installed executable"
    xdotool windowfocus "$wid" key --clearmodifiers ctrl+w
    for i in $(seq 1 40); do
      if ! kill -0 "$pid" 2>/dev/null; then break; fi
      sleep .25
    done
    if kill -0 "$pid" 2>/dev/null; then
      echo "The desktop process did not exit on window close"
      exit 1
    fi
    wait "$pid"
    echo "Closing the dedicated window stopped the backend"
  ' sh "$binary"
before=$(sha256sum "$library")
dpkg -i "$package"
test "$before" = "$(sha256sum "$library")"
echo "Reinstallation preserved the SQLite database byte for byte"
dpkg --purge farahat-pattern-digitizer
test ! -e "$binary"
test ! -e "$desktop"
test -f /output/user-data/farahat-pattern-digitizer/library/library.db
echo "Purge removed application and launcher and preserved the user library"
