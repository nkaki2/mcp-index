#!/usr/bin/env python3
"""site/ + data/*.json を dist/ に組み立てる (GitHub Pages 公開用)。"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "site", DIST)
    (DIST / "data").mkdir()
    for name in ("annotations.json", "registry-index.json"):
        src = ROOT / "data" / name
        if src.exists():
            shutil.copy2(src, DIST / "data" / name)
        else:
            print(f"警告: {src} がありません (空として公開されます)")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built -> {DIST}")

if __name__ == "__main__":
    main()
