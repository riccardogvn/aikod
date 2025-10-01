"""
io_loader.py
~~~~~~~~~~~~
Dataset loader & pre‑filter utilities for the graph‑tool project.

*   Accepts **mixed** or **split** JSON files containing nodes and/or edges.
*   Attempts to autodetect the edge format (dict with `src`/`dest`, Vis‑Network `{from,to}`,
    or triple list/tuple). If detection fails and `keep_edges=True`, it raises
    `EdgeFormatError`, allowing the UI to prompt the user for a manual override.
*   Keyword filtering modes: "all" | "good" | "good-bad".
*   Prunes edges whose endpoints are filtered‑out nodes.

Author: ChatGPT refactor — 2025‑06‑06
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List, Dict, Tuple, Any, Optional, Union

__all__ = [
    "EdgeFormatError",
    "EdgeTriple",
    "NodeDict",
    "detect_edge",
    "load_dataset",
]

# ---------------------------------------------------------------------------
# Types & Exceptions
# ---------------------------------------------------------------------------

EdgeTriple = Tuple[str, str, str]
NodeDict = Dict[str, Any]

class EdgeFormatError(RuntimeError):
    """Raised when no known edge pattern matches the supplied records."""

    def __init__(self, samples: List[Any]):
        super().__init__(
            "Unrecognised edge format; user intervention required to choose the correct layout."
        )
        self.samples: List[Any] = samples  # up to five example records

# ---------------------------------------------------------------------------
# Edge detection helpers
# ---------------------------------------------------------------------------

def _edge_from_dict(rec: Dict[str, Any]) -> Optional[EdgeTriple]:
    """Handle common *dict* edge schemata."""
    # 1) {"src": "…", "dest": "…", "taxonomy_url": "…"}
    if "src" in rec and "dest" in rec:
        rel = rec.get("taxonomy_url") or rec.get("rel") or rec.get("type") or ""
        return rec["src"], str(rel), rec["dest"]

    # 2) Vis‑Network style: {"from": "…", "to": "…", "label": "…"}
    if "from" in rec and "to" in rec:
        rel = rec.get("label") or rec.get("type") or ""
        return rec["from"], str(rel), rec["to"]

    return None

def detect_edge(rec: Any) -> Optional[EdgeTriple]:
    """Return `(src, rel, dst)` if *rec* is interpretable as an edge, otherwise *None*."""
    if isinstance(rec, dict):
        return _edge_from_dict(rec)

    # 3) Triple list/tuple: [src, rel, dst]
    if isinstance(rec, (list, tuple)) and len(rec) == 3:
        src, rel, dst = rec
        return str(src), str(rel), str(dst)

    return None

# ---------------------------------------------------------------------------
# Dataset loader
# ---------------------------------------------------------------------------

def load_dataset(
    paths: Iterable[Union[str, Path]],
    *,
    keep_edges: bool = True,
    kw_mode: str = "all",
    good_kw: Optional[List[str]] = None,
    bad_kw: Optional[List[str]] = None,
) -> Tuple[List[NodeDict], List[EdgeTriple]]:
    """Load **one or many** JSON files, returning `(nodes, edges)`.

    Parameters
    ----------
    paths : list‑like[str | Path]
        Files selected by the user (may contain nodes, edges, or a mixture).
    keep_edges : bool, default **True**
        If *False*, discards *all* original edges and returns an empty list.
    kw_mode : "all" | "good" | "good-bad"
        Filtering strategy.
    good_kw / bad_kw : list[str] | None
        Runtime overrides; if *None*, we fallback to defaults in `config.py`.
    """

    # --------------------------------------------------
    # 1) Parse all records into nodes / edge triples
    # --------------------------------------------------
    nodes: Dict[str, NodeDict] = {}
    edges: List[EdgeTriple] = []
    edge_errors: List[Any] = []

    for path in paths:
        path = Path(path)
        with path.open("r", encoding="utf‑8") as fh:
            try:
                data = json.load(fh)
            except json.JSONDecodeError as err:
                raise ValueError(f"{path}: not valid JSON — {err}") from err

        if not isinstance(data, list):
            raise ValueError(f"{path}: top‑level JSON object must be a list")

        for rec in data:
            if isinstance(rec, dict) and "uuid" in rec:
                # -------- node --------
                nodes[rec["uuid"]] = rec
                continue

            # -------- edge candidate --------
            tup = detect_edge(rec)
            if tup:
                if keep_edges:
                    edges.append(tup)
            else:
                edge_errors.append(rec)

    # --------------------------------------------------
    # 2) Edge format sanity check
    # --------------------------------------------------
    if edge_errors and keep_edges:
        raise EdgeFormatError(edge_errors[:5])

    # --------------------------------------------------
    # 3) Keyword filtering
    # --------------------------------------------------
    nodes = _filter_nodes(nodes.values(), kw_mode, good_kw, bad_kw)

    # --------------------------------------------------
    # 4) Prune edges whose endpoints were filtered out
    # --------------------------------------------------
    if keep_edges:
        edges = _prune_edges(edges, nodes)
    else:
        edges = []

    return list(nodes.values()), edges

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _filter_nodes(
    nodes: Iterable[NodeDict],
    kw_mode: str,
    good_kw: Optional[List[str]],
    bad_kw: Optional[List[str]],
) -> Dict[str, NodeDict]:
    """Return dict keyed by UUID after keyword filtering."""
    if kw_mode == "all":
        return {n["uuid"]: n for n in nodes}

    from config import GOOD_KEYWORDS_DEFAULT, BAD_KEYWORDS_DEFAULT  # local import to avoid cycles

    good_kw_set = set(
        k.strip().lower() for k in (good_kw if good_kw is not None else GOOD_KEYWORDS_DEFAULT)
    )
    bad_kw_set = set(
        k.strip().lower() for k in (bad_kw if bad_kw is not None else BAD_KEYWORDS_DEFAULT)
    )

    filtered: Dict[str, NodeDict] = {}
    for n in nodes:
        node_kws = set(kw.lower() for kw in n.get("keywords", []))

        if kw_mode == "good":
            if node_kws & good_kw_set:
                filtered[n["uuid"]] = n
        elif kw_mode == "good-bad":
            if (node_kws & good_kw_set) and not (node_kws & bad_kw_set):
                filtered[n["uuid"]] = n
        else:
            raise ValueError(f"kw_mode must be 'all', 'good', or 'good-bad' (got {kw_mode})")

    return filtered


def _prune_edges(edges: List[EdgeTriple], nodes: Dict[str, NodeDict]) -> List[EdgeTriple]:
    uuids = set(nodes.keys())
    return [e for e in edges if e[0] in uuids and e[2] in uuids]

# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Load & inspect dataset JSONs.")
    ap.add_argument("files", nargs="+", help="JSON file(s) containing nodes and/or edges")
    ap.add_argument("--no-edges", action="store_false", dest="keep_edges", help="Ignore original edges")
    ap.add_argument("--kw-mode", default="all", choices=["all", "good", "good-bad"], help="Keyword filtering mode")
    args = ap.parse_args()

    ns, es = load_dataset(args.files, keep_edges=args.keep_edges, kw_mode=args.kw_mode)
    print(f"Loaded {len(ns)} nodes, {len(es)} edges.")
