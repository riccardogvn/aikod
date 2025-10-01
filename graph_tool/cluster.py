#%% ─── src/cluster.py ─────────────────────────────────────────────────────
import json, faiss, numpy as np
#%%
from src import config as C          # SIM_THRESHOLD, … paths

PHASH_DIST = 1        # ≤1 bit ⇒ consider “identical”

def run() -> None:
    # ── 0. load stuff in the SAME order ────────────────────────────────
    g       = json.loads(C.GRAPH_JSON.read_text("utf-8"))
    vecs    = np.load(C.EMB_FILE).astype("float32")
    hashes  = np.load(C.HASH_FILE)
    ids     = np.load(C.IDS_FILE)                # † saved by embed.py

    assert len(vecs)==len(hashes)==len(ids), "⊗ embed/hash/id mismatch!"

    # ── 1. exact/near-duplicate (pHash)  ───────────────────────────────
    dup_edges, canon = [], {}          # phash → canonical idx
    for i, h in enumerate(hashes):
        hit = canon.get(h)
        # Hamming distance test only if we’ve seen the hash before
        if hit is not None and bin(h ^ hashes[hit]).count("1") <= PHASH_DIST:
            dup_edges.append({
                "from"  : str(ids[i]),
                "to"    : str(ids[hit]),
                "type"  : "EQUAL_TO",
                "weight": 1.0
            })
        else:
            canon[h] = i

    # ── 2. perceptual similarity (CLIP cosine) ─────────────────────────
    faiss.normalize_L2(vecs)
    index = faiss.IndexFlatIP(vecs.shape[1])
    index.add(vecs)
    D, I = index.search(vecs, 10)

    eq_set   = {(e["from"], e["to"]) for e in dup_edges}
    sim_edges = []
    for i, (rowD, rowI) in enumerate(zip(D, I)):
        src = str(ids[i])
        for d, j in zip(rowD[1:], rowI[1:]):      # skip self
            tgt = str(ids[int(j)])
            if src == tgt:           continue          # self-loop guard
            if (src, tgt) in eq_set or (tgt, src) in eq_set:
                continue                              # already EQUAL_TO
            if d < C.SIM_THRESHOLD:  continue
            sim_edges.append({
                "from"  : src,
                "to"    : tgt,
                "type"  : "SIMILAR",
                "weight": float(d)
            })
    
    for eddy in g['edges']:
        if eddy['type'] == 'SIMILAR' or eddy['type'] == 'EQUAL_TO':
            g['edges'].remove(eddy)
    # ── 3. merge & dedup edges  ────────────────────────────────────────
    def k(e):           # stable key: (from,to,type)
        return e["from"], e["to"], e.get("type")

    edge_map = {k(e): e for e in g["edges"]}     # old edges first
    for e in dup_edges + sim_edges:              # add/keep new ones
        edge_map.setdefault(k(e), e)

    g["edges"] = list(edge_map.values())         # nodes stay untouched

    C.GRAPH_JSON.write_text(
        json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"➕  {len(dup_edges):,} EQUAL_TO  +  {len(sim_edges):,} SIMILAR edges")

if __name__ == "__main__":
    run()
