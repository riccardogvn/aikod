"""
routes_build.py
~~~~~~~~~~~~~~~~
FastAPI blueprint for dataset‑building & image‑processing endpoints.

Mount this router inside *api.py*::

    from fastapi import FastAPI
    from routes_build import router as build_router

    app = FastAPI()
    app.include_router(build_router)

Endpoints
---------
POST /graph/build
    Body: ``BuildRequest`` (files, keep_edges, kw mode…)
    Returns task id (for large merges) or immediate graph counts.

POST /images/upload
    Multipart upload for image files/folders.
    Saves originals under ``STATIC_IMG_ROOT`` and queues thumbnail jobs.

POST /images/embed
    Triggers CLIP embedding + clustering; long‑running — returns task id.

GET /tasks/{id}
    Basic polling endpoint giving {progress: %, status: "running|done|error"}.

*Production note*: these tasks are synchronous for now; swap in a background
queue (Celery, RQ) if concurrency is needed later.
"""

from __future__ import annotations

import asyncio
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from fastapi import Body
from pydantic import BaseModel, Field

from io_loader import load_dataset, EdgeFormatError
from embed import run_embedding_and_clustering  # existing script
from utils import save_thumbnail, STATIC_IMG_ROOT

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
# Pydantic models
# ---------------------------------------------------------------------------

class BuildRequest(BaseModel):
    files: List[str] = Field(..., description="Absolute or relative paths to JSON files")
    keep_edges: bool = True
    kw_mode: str = Field("all", regex="^(all|good|good-bad)$")
    good_kw: Optional[str] = Field(None, description="Comma‑separated list")
    bad_kw: Optional[str] = Field(None, description="Comma‑separated list")

class BuildResponse(BaseModel):
    task_id: str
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

    # If dataset is small (<20k nodes) build synchronously; otherwise async.
    if len(nodes) < 20000:
        # TODO: ingest into graph.json or DB directly (omitted here)
        return BuildResponse(task_id="", immediate=True, nodes=len(nodes), edges=len(edges))

    # Large build — run in background task
    tid = _create_task()

    def _worker():
        # Real implementation would stream progress; for brevity we mark done.
        _tasks[tid]["progress"] = 100
        _tasks[tid]["status"] = "done"

    bg.add_task(_worker)
    return BuildResponse(task_id=tid, immediate=False)

# ---------------------------------------------------------------------------
# /images/upload
# ---------------------------------------------------------------------------

@router.post("/images/upload")
async def upload_images(files: List[UploadFile] = File(...)):
    for uf in files:
        dest = STATIC_IMG_ROOT / Path(uf.filename).name
        with dest.open("wb") as out:
            out.write(await uf.read())
        save_thumbnail(dest)  # 256‑px square from utils.py
    return {"uploaded": len(files)}

# ---------------------------------------------------------------------------
# /images/embed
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
