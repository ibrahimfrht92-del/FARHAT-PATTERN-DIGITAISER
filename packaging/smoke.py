"""Check the installed Linux app over loopback with an isolated user directory."""
import argparse
import hashlib
import json
from pathlib import Path
import signal
import socket
import subprocess
import time
import urllib.error
import urllib.request


def request(url, method="GET", data=None, **headers):
    req = urllib.request.Request(url, method=method, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        raise AssertionError(f"{method} {url}: {exc.code} {exc.read().decode(errors='replace')}") from exc


def api(url, name, body):
    return json.loads(request(url + "/api/" + name, "POST", json.dumps(body).encode(),
                              **{"X-Farahat": "1", "Content-Type": "application/json"}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary")
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 8731))
        reserved.listen()
        start = time.monotonic()
        server = subprocess.Popen([args.binary, "--serve-only"], stdout=subprocess.PIPE, text=True)
        try:
            url = server.stdout.readline().strip()
            assert url.startswith("http://127.0.0.1:") and not url.endswith(":8731"), url
            print(f"Port conflict fallback {url}, startup ready in {time.monotonic() - start:.3f} s")
            assert b"Farahat Pattern Digitizer" in request(url)
            assert json.loads(request(url + "/desktop-info"))["version"] == args.version
            duplicate = subprocess.run([args.binary, "--serve-only"], capture_output=True, text=True, timeout=15)
            assert duplicate.returncode == 1 and "existing application" in duplicate.stderr
            print("Duplicate launch blocked")
            settings = api(url, "settings", {})
            api(url, "settings", dict(settings, threshold=153))
            assert api(url, "settings", {})["threshold"] == 153
            api(url, "settings", settings)
            data = request(url + "/sample")
            digest = hashlib.sha256(data).hexdigest()
            job = json.loads(request(url + "/upload", "POST", data,
                                     **{"X-Farahat": "1", "X-Digest": digest, "Content-Type": "image/png"}))["job"]
            for _ in range(250):
                status = json.loads(request(url + "/jobs"))[job]
                if status["state"] in ("done", "error"):
                    break
                time.sleep(.1)
            assert status["state"] == "done", status
            assert len(status["ids"]) == 5
            candidate = status["ids"][0]
            api(url, "confirm", {"id": candidate, "total": 5, "separate": True})
            original = api(url, "get", {"id": candidate})
            api(url, "save", {"id": candidate, "name": "اسطمبة اختبار"})
            saved = api(url, "get", {"id": candidate})
            assert saved["name"] == "اسطمبة اختبار" and saved["version"] == original["version"] + 1
            print("Synthetic capture produced five patterns and saved a new Arabic-named version")
            for fmt, signature in [("dxf", b"SECTION"), ("svg", b"<svg"), ("pdf", b"%PDF"), ("png", b"\x89PNG")]:
                output = request(url + "/export/" + fmt + "?id=" + candidate)
                assert signature in output[:512], fmt
                print(fmt, len(output), "bytes")
            board = request(url + "/board/json")
            assert json.loads(board)["width"] == json.loads(board)["height"] == 1500
            (args.evidence / "test-library.zip").write_bytes(request(url + "/backup"))
            api(url, "settings", dict(settings, threshold=153))
            print("Downloaded backup and 1500 mm calibration board. Saved a nondefault setting.")
            peak = next(s.strip() for s in Path(f"/proc/{server.pid}/status").read_text().splitlines()
                        if s.startswith("VmHWM:"))
            print("Server-only peak RSS", peak)
        finally:
            server.send_signal(signal.SIGTERM)
            assert server.wait(timeout=20) == 0
        try:
            request(url)
        except urllib.error.URLError:
            print("Loopback listener stopped after SIGTERM")
        else:
            raise AssertionError("Loopback listener remained active")


if __name__ == "__main__":
    main()
