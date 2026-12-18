#!/bin/sh
# Run as container root in the isolated Debian test image, with --network none.
set -eu
binary=/opt/farahat-pattern-digitizer/FarahatPatternDigitizer
dpkg -i /inputs/farahat-pattern-digitizer_1.2.0_amd64.deb
useradd -m farahattest
install -d -o farahattest -g farahattest /output /output/user-data
desktop=/usr/share/applications/farahat-pattern-digitizer.desktop
test -r "$desktop"
test -r /usr/share/applications/farahat-restore.desktop
grep -Fx "Exec=$binary" "$desktop"
grep -Fx "Terminal=false" "$desktop"
runuser -u farahattest -- env XDG_DATA_HOME=/output/user-data python3 /inputs/smoke.py "$binary" /output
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
library=/output/user-data/farahat-pattern-digitizer/library/library.db
before=$(sha256sum "$library")
dpkg -i /inputs/farahat-pattern-digitizer_1.2.0_amd64.deb
test "$before" = "$(sha256sum "$library")"
echo "Reinstallation preserved the SQLite database byte for byte"
dpkg --purge farahat-pattern-digitizer
test ! -e "$binary"
test ! -e "$desktop"
test -f /output/user-data/farahat-pattern-digitizer/library/library.db
echo "Purge removed application and launcher and preserved the user library"
