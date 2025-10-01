# ─── src/collect.py ──────────────────────────────────────────────────────
from __future__ import annotations
import argparse, json, os, pathlib, sys
from typing import Dict, List, Set

# ─── optional Tk (multi-file) picker ────────────────────────────────────
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
    HAVE_TK = True
except Exception:
    HAVE_TK = False

OUT_FILE = pathlib.Path("data/total.json")


# -----------------------------------------------------------------------
# basic helpers
# -----------------------------------------------------------------------
def load_json(path: pathlib.Path) -> List[dict]:
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:
        print(f"⚠  skip {path}: {exc}")
        return []


def walk_dir(folder: pathlib.Path, recurse: bool = True) -> List[pathlib.Path]:
    """Return all *.json* files under *folder*."""
    if recurse:
        return [p for p in folder.rglob("*.json") if p.is_file()]
    else:
        return [p for p in folder.glob("*.json") if p.is_file()]


def add_nodes(source: List[dict],
              all_nodes: List[dict],
              seen: Set[str]) -> None:
    """Filter + deduplicate and extend *all_nodes* in-place."""
    for entry in source:
        if not isinstance(entry, dict):
            continue
        if "src" in entry:                 # relationship dict → skip
            continue
        uid = str(entry.get("uuid") or entry.get("id") or "")
        if uid and uid not in seen:
            seen.add(uid)
            all_nodes.append(entry)


# -----------------------------------------------------------------------
# Tk multi-file picker  (returns when user cancels)
# -----------------------------------------------------------------------
def pick_many_files() -> List[pathlib.Path]:
    if not HAVE_TK:
        print("⚠  --pick ignored: Tk not available")
        return []

    root = tk.Tk(); root.withdraw()
    picked: List[pathlib.Path] = []

    while True:
        paths = filedialog.askopenfilenames(
            title="Select one or more JSON files",
            filetypes=[("JSON files","*.json"),("All","*.*")]
        )
        if not paths:
            break                    # user pressed Cancel → done
        picked.extend(pathlib.Path(p) for p in paths)
        if not messagebox.askyesno("Pick more?",
                                   "Do you want to add more files?"):
            break
    return picked


# -----------------------------------------------------------------------
# main collector
# -----------------------------------------------------------------------
def collect(folder: pathlib.Path,
            gui_pick: bool = False,
            recurse: bool = True) -> None:

    all_nodes: List[dict] = []
    seen_uuids: Set[str]  = set()

    # 1) scan folder -----------------------------------------------------
    for p in walk_dir(folder, recurse=recurse):
        add_nodes(load_json(p), all_nodes, seen_uuids)

    # 2) zero-or-more GUI picks -----------------------------------------
    if gui_pick:
        for p in pick_many_files():
            add_nodes(load_json(p), all_nodes, seen_uuids)

    # 3) write merged file ----------------------------------------------
    OUT_FILE.parent.mkdir(exist_ok=True)
    OUT_FILE.write_text(json.dumps(all_nodes, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    print(f"✔  wrote {len(all_nodes):,} objects → {OUT_FILE.relative_to(pathlib.Path().resolve())}")


# -----------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------
def main(argv: List[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description="Merge *object* dicts (uuid/id) into data/total.json")
    ap.add_argument("folder",
        help="Folder containing many .json files (scanned recursively).")
    ap.add_argument("--pick", action="store_true",
        help="Open a GUI dialog repeatedly to add extra JSON files.")
    ap.add_argument("--nonrecursive", action="store_true",
        help="Scan only the top level of the folder (no sub-dirs).")
    args = ap.parse_args(argv)

    collect(pathlib.Path(args.folder).expanduser().resolve(),
            gui_pick=args.pick,
            recurse=not args.nonrecursive)


if __name__ == "__main__":
    main()
