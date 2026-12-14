#!/usr/bin/env python3
"""Copy the site into _site and stamp the GitHub Pages base path.

actions/configure-pages supplies:
  BASE_PATH  example: /soulsvitality   (empty at a domain root)
  BASE_URL   example: https://actuallykatsu.github.io/soulsvitality

Tokens in the source:
  __BASE_PATH__  replaced with BASE_PATH, no trailing slash
  __BASE_URL__   replaced with BASE_URL, no trailing slash
"""

import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "_site"
PUBLISH = ("index.html", "css", "js", "data", "assets")
TEXT_SUFFIXES = {".html", ".css", ".js", ".json", ".svg", ".webmanifest", ".txt"}


def value(name: str, default: str) -> str:
    if name in os.environ:
        return os.environ[name].strip().rstrip("/")
    return default.rstrip("/")


def main() -> None:
    base_path = value("BASE_PATH", "/soulsvitality")
    base_url = value("BASE_URL", "https://actuallykatsu.github.io/soulsvitality")

    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir()

    for name in PUBLISH:
        src = ROOT / name
        dst = DEST / name
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)

    leftover = []
    for path in DEST.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        stamped = text.replace("__BASE_PATH__", base_path).replace("__BASE_URL__", base_url)
        if stamped != text:
            path.write_text(stamped, encoding="utf-8")
        if "__BASE_" in stamped:
            leftover.append(path.relative_to(DEST))

    if leftover:
        raise SystemExit("unstamped tokens remain: " + ", ".join(map(str, leftover)))

    logo = DEST / "assets" / "logo.png"
    audio = DEST / "assets" / "audio" / "summon-the-rawk.mp3"
    if not logo.exists() or not audio.exists():
        raise SystemExit("stamped site is missing the logo or the music file")

    print(f"base_path={base_path or '/'} base_url={base_url} -> {DEST}")


if __name__ == "__main__":
    main()
