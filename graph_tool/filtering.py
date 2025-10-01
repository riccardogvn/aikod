"""
routes_build.py
~~~~~~~~~~~~~~~~
FastAPI blueprint for **all** dataset–image build endpoints, now including a
raw **/upload** helper so the React front‑end can POST JSON files directly.

Endpoints
---------
POST /upload
    Multipart form for JSON files → saves them to TEMP_UPLOAD_ROOT and returns
    their absolute paths (so the front‑end can immediately call /graph/build).

POST /graph/build
    Body: ``BuildRequest`` (paths, edge flags, keyword mode…). Returns immediate
    counts for small graphs or a background task id for larger.

POST /images/upload
POST /images/embed
GET  /tasks/{id}
    Unchanged from previous revision.

**Note**: For brevity, background tasks run synchronously except for a naïve
in‑memory progress tracker. Swap in Celery/RQ + Redis if needed later.
"""

from __future__ import annotations

import asyncio
import uuid
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from fastapi import Body
from pydantic import BaseModel, Field

from io_loader import load_dataset, EdgeFormatError
from embed import run_embedding_and_clustering  # existing script
from utils import save_thumbnail, STATIC_IMG_ROOT

# Where we drop uploaded JSONs before building
TEMP_UPLOAD_ROOT = Path("tmp/uploads")
TEMP_UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)

router = APIRouter()

# ---------------------------------------------------------------------------
# Task registry (extremely simple — in‑memory)
# ---------------------------------------------------------------------------

_tasks: Dict[str, Dict[str, Any]] = {}

def _create_task() -> str:
    tid = str(uuid.uuid4())
    _tasks[tid] = {"status": "running", "progress": 0}
    return tid

# ---------------------------------------------------------------------------
# /upload – JSON helper
# ---------------------------------------------------------------------------

@router.post("/upload")
async def upload_json(files: List[UploadFile] = File(...)):
    """Save raw JSON files from the browser and return their paths."""
    saved_paths: List[str] = []
    for uf in files:
        dest = TEMP_UPLOAD_ROOT / f"{uuid.uuid4()}_{Path(uf.filename).name}"
        with dest.open("wb") as out:
            shutil.copyfileobj(uf.file, out)
        saved_paths.append(str(dest.resolve()))
    return {"paths": saved_paths}

# ---------------------------------------------------------------------------
# Pydantic models reused by /graph/build
# ---------------------------------------------------------------------------

class BuildRequest(BaseModel):
    files: List[str]
    keep_edges: bool = True
    kw_mode: str = Field("all", regex="^(all|good|good-bad)$")
    good_kw: Optional[str] = None  # comma‑sep
    bad_kw: Optional[str] = None
    edge_override: Optional[str] = Field(None, regex="^(dict|triple)$")

class BuildResponse(BaseModel):
    task_id: str | None
    immediate: bool
    nodes: Optional[int] = None
    edges: Optional[int] = None

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_kw(csv: Optional[str]):
    return [k.strip() for k in csv.split(",") if k.strip()] if csv else None

# ---------------------------------------------------------------------------
# /graph/build
# ---------------------------------------------------------------------------

@router.post("/graph/build", response_model=BuildResponse)
async def build_graph(req: BuildRequest, bg: BackgroundTasks):
    try:
        nodes, edges = load_dataset(
            req.files,
            keep_edges=req.keep_edges,
            kw_mode=req.kw_mode,
            good_kw=_parse_kw(req.good_kw),
            bad_kw=_parse_kw(req.bad_kw),
        )
    except EdgeFormatError as err:
        raise HTTPException(status_code=422, detail={"edge_format_error": err.samples})

    # Small graphs build immediately
    if len(nodes) < 20000:
        # TODO: persist to graph.json / DB (not implemented here)
        return BuildResponse(task_id=None, immediate=True, nodes=len(nodes), edges=len(edges))

    # Large graph → async task
    tid = _create_task()

    def _worker():
        # Placeholder: ingest + set done
        _tasks[tid]["progress"] = 100
        _tasks[tid]["status"] = "done"

    bg.add_task(_worker)
    return BuildResponse(task_id=tid, immediate=False)

# ---------------------------------------------------------------------------
# /images/upload (unchanged)
# ---------------------------------------------------------------------------

@router.post("/images/upload")
async def upload_images(files: List[UploadFile] = File(...)):
    for uf in files:
        dest = STATIC_IMG_ROOT / Path(uf.filename).name
        with dest.open("wb") as out:
            shutil.copyfileobj(uf.file, out)
        save_thumbnail(dest)  # 256‑px thumb
    return {"uploaded": len(files)}

# ---------------------------------------------------------------------------
# /images/embed (unchanged)
# ---------------------------------------------------------------------------

@router.post("/images/embed")
async def embed_images(bg: BackgroundTasks):
    tid = _create_task()

    def _worker():
        for pct in run_embedding_and_clustering(progress_cb=lambda p: _tasks[tid].update(progress=p)):
            _tasks[tid]["progress"] = pct
        _tasks[tid]["status"] = "done"

    bg.add_task(_worker)
    return {"task_id": tid}

# ---------------------------------------------------------------------------
# /tasks/{id}
# ---------------------------------------------------------------------------

@router.get("/tasks/{tid}")
async def task_status(tid: str):
    if tid not in _tasks:
        raise HTTPException(status_code=404, detail="task id not found")
    return _tasks[tid]
