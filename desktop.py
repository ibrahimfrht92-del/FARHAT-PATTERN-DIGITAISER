"""Own the desktop browser, loopback server, and per-user data lifecycle."""
import argparse
import contextlib
from html import escape
from http.client import HTTPConnection
import logging
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
from logging.handlers import RotatingFileHandler

NAME = "Farahat Pattern Digitizer"
ARABIC = "فرحات لرقمنة الاسطمبات"


def user_home():
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "Farahat Pattern Digitizer"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "farahat-pattern-digitizer"


@contextlib.contextmanager
def instance_lock(home):
    with (home / "desktop.lock").open("a+b") as lock:
        lock.seek(0, os.SEEK_END)
        if not lock.tell():
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Close the existing application window first. أغلق نافذة البرنامج المفتوحة أولاً.") from exc
        yield


def browser_binary():
    if sys.platform == "win32":
        for name in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
            base = os.environ.get(name)
            if base:
                for subpath in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
                    candidate = Path(base) / subpath
                    if candidate.is_file():
                        return str(candidate)
    else:
        for command in ("chromium", "chromium-browser", "google-chrome", "microsoft-edge"):
            path = shutil.which(command)
            if path:
                return path
    raise RuntimeError("Install Chromium or Microsoft Edge to open the desktop window. ثبّت متصفح Chromium أو Edge.")


def browser_environment():
    env = os.environ.copy()
    if getattr(sys, "frozen", False) and sys.platform != "win32":
        inherited = env.pop("LD_LIBRARY_PATH_ORIG", None)
        env.pop("LD_LIBRARY_PATH", None)
        if inherited:
            env["LD_LIBRARY_PATH"] = inherited
    return env


def run_server(home, serve_only):
    from waitress import create_server
    import app as service
    try:
        server = create_server(service.app, host="127.0.0.1", port=8731, threads=4,
                               max_request_body_size=service.limit)
    except OSError:
        server = create_server(service.app, host="127.0.0.1", port=0, threads=4,
                               max_request_body_size=service.limit)
    url = f"http://127.0.0.1:{server.effective_port}"
    worker = threading.Thread(target=server.run, daemon=True)
    worker.start()
    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())
    browser = None
    try:
        probe = HTTPConnection("127.0.0.1", server.effective_port, timeout=8)
        try:
            probe.request("GET", "/web/icon.svg")
            if probe.getresponse().status != 200:
                raise RuntimeError("The server started, but the installed frontend files are missing.")
        finally:
            probe.close()
        logging.info("Ready at %s", url)
        if serve_only:
            print(url, flush=True)
            stop.wait()
            return
        command = [browser_binary(), f"--user-data-dir={home / 'window'}", f"--app={url}",
                   "--no-first-run", "--no-default-browser-check", "--disable-background-mode",
                   "--disable-background-networking", "--disable-component-update",
                   "--disable-sync", "--metrics-recording-only"]
        browser = subprocess.Popen(command, env=browser_environment(), cwd=home,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
        while not stop.wait(.25):
            if browser.poll() is not None:
                if browser.returncode:
                    raise RuntimeError("The application window did not open. Close any Farahat browser window and retry.")
                break
    finally:
        if browser and browser.poll() is None:
            browser.terminate()
            try:
                browser.wait(timeout=6)
            except subprocess.TimeoutExpired:
                browser.kill()
                browser.wait()
        service.stop_mobile()
        server.close()
        server.task_dispatcher.shutdown()
        service.pool.shutdown(wait=True)
        worker.join(timeout=2)
        logging.info("Backend stopped")


def recover(home, archive):
    from desktop_recovery import recover_archive
    title = f"{NAME} • Restore / استعادة"
    question = ("Activate this backup? The existing library will be kept in a dated folder.\n"
                "هل تريد استعادة النسخة؟ ستُحفظ المكتبة الحالية في مجلد مؤرخ.")
    if sys.platform == "win32":
        import tkinter as tk
        from tkinter import filedialog, messagebox
        window = tk.Tk()
        window.withdraw()
        try:
            selected = archive or filedialog.askopenfilename(title=title,
                                                             filetypes=[("Farahat backup ZIP", "*.zip")])
            if selected and messagebox.askokcancel(NAME, question):
                messagebox.showinfo(NAME, restored(recover_archive(home, Path(selected))))
        finally:
            window.destroy()
        return
    zenity = shutil.which("zenity")
    if not zenity:
        raise RuntimeError("Install Zenity to restore a library. ثبّت Zenity لاستعادة المكتبة.")
    env = browser_environment()
    if not archive:
        choice = subprocess.run([zenity, "--file-selection", "--title", title, "--file-filter", "*.zip"],
                                env=env, capture_output=True, text=True, check=False)
        if choice.returncode == 1:
            return
        choice.check_returncode()
        archive = choice.stdout.removesuffix("\n")
    confirm = subprocess.run([zenity, "--question", "--title", title, "--text", question],
                             env=env, check=False)
    if confirm.returncode == 0:
        message = restored(recover_archive(home, Path(archive)))
        subprocess.run([zenity, "--info", "--title", title, "--text", escape(message)],
                       env=env, check=False)


def restored(prior):
    message = "Backup restored. Open Farahat Pattern Digitizer.\nتمت الاستعادة. افتح البرنامج."
    if prior:
        message += f"\n\nPrevious library / المكتبة السابقة\n{prior}"
    return message


def show_error(message):
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message, NAME, 0x10)
    elif os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        for command, args in (("zenity", ["--error", "--title", NAME, "--text", escape(message)]),
                              ("xmessage", ["-center", message])):
            executable = shutil.which(command)
            if executable:
                subprocess.run([executable, *args], env=browser_environment(), check=False)
                return


def main():
    parser = argparse.ArgumentParser(prog="farahat-pattern-digitizer")
    parser.add_argument("--serve-only", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--restore", nargs="?", const="", metavar="BACKUP")
    options = parser.parse_args()
    home = user_home()
    try:
        home.mkdir(parents=True, exist_ok=True, mode=0o700)
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", encoding="utf-8",
                            handlers=[RotatingFileHandler(home / "startup.log", maxBytes=512 * 1024, backupCount=2, encoding="utf-8")])
        with instance_lock(home):
            from desktop_recovery import resume_activation
            resume_activation(home)
            if options.restore is not None:
                recover(home, options.restore)
            else:
                os.environ["FARAHAT_DATA"] = str(home / "library")
                os.environ["FARAHAT_DESKTOP"] = "1"
                run_server(home, options.serve_only)
    except Exception as exc:
        logging.exception("Desktop startup or recovery failed")
        message = f"{exc}\n\nData and startup log / البيانات وسجل التشغيل\n{home}"
        if sys.stderr:
            print(message, file=sys.stderr)
        if not options.serve_only:
            show_error(message)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
