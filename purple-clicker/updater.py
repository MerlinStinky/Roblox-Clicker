# Checks the latest GitHub release and replaces the running .exe if it is newer.
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

from build_info import REPO, VERSION

def version_tuple(v):
    return tuple(int(n) for n in v.lstrip("v").split("."))

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "purple-clicker"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read()

def update():
    """Return True if a new version was installed and started."""
    if not getattr(sys, "frozen", False) or not REPO:
        return False          # only the built .exe updates itself
    exe = sys.executable
    old = exe + ".old"
    try:
        os.remove(old)        # left over from the last update
    except OSError:
        pass

    release = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases/latest"))
    tag = release["tag_name"]
    if version_tuple(tag) <= version_tuple(VERSION):
        return False
    if input(f"Version {tag} is available. Update now? (y/n) ").strip().lower() != "y":
        return False

    asset = next(a for a in release["assets"] if a["name"] == "PurpleClicker.exe")
    data = fetch(asset["browser_download_url"])
    digest = asset.get("digest")
    if digest and digest != "sha256:" + hashlib.sha256(data).hexdigest():
        raise ValueError("download is damaged")

    with open(exe + ".new", "wb") as f:
        f.write(data)
    os.rename(exe, old)       # Windows lets you rename a running .exe
    try:
        os.rename(exe + ".new", exe)
    except OSError:
        os.rename(old, exe)
        raise
    subprocess.Popen([exe], env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"},
                     creationflags=subprocess.CREATE_NEW_CONSOLE)
    return True
