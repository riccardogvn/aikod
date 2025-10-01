#%%
from __future__ import annotations            # optional, but nice
import json, pathlib, sys
from tqdm import tqdm
from src import config as C
import os
from io import BytesIO
from pathlib import Path
from src.preprocess import selectFile

from PIL import Image, UnidentifiedImageError
from imagehash import phash
#%%
# ----------------------------------------------------------------------
# 0.  helpers
# ----------------------------------------------------------------------
GOOD = {w.lower() for w in C.ALLOWED_KEYWORDS}
BAD  = {w.lower() for w in C.NOT_ALLOWED_KEYWORDS}
KW_TAG      = "kw_"
PLACEHOLDER = None                            # put a placeholder img URL if you wish


# ----------------------------------------------------------------------
# 1.  main
# ----------------------------------------------------------------------
def run(data_folder = 'preprocessed_data/', outfile = 'data/graph.json',whole=False, select=False):
    """
    Build / extend *outfile* from raw nodes or from a JSON file path.
    Keeps nodes with a valid image, passes keyword filters, and adds
    keyword nodes + edges.  Merges with any existing graph JSON.
    """

    # ---------- accept either an in-memory list or a JSON filepath -------
    if select:
        file = selectFile()
    print(whole)
    if data_path:
        full_filename = "%s/%s" % (data_folder,data_path)
        with open(full_filename,'r',encoding='utf-8') as f:
            raw_nodes+=json.load(f)
    else:


        for _,file in enumerate(os.listdir(data_folder)):
            if 'total' in file or 'clean' in file:
                full_filename = "%s/%s" % (data_folder,file)

                try:
                    with open(full_filename,'r',encoding='utf-8') as f:
                        raw_nodes += json.load(f)
                except: pass

    print(full_filename)

    
    if isinstance(raw_nodes, (str, pathlib.Path)):
        raw_nodes = json.loads(pathlib.Path(raw_nodes)
                               .read_text(encoding="utf-8"))

    flat_nodes: dict[str, dict]   = {}        # id → node dict
    flat_edges: set[tuple[str,str,str,float]] = set()   # (from, to)
    print(whole)
    if whole == True:
        _raw_nodes = [node for node in raw_nodes if 'uuid' in node]
        _raw_edges = [edge for edge in raw_nodes if 'src' in edge]
        print(len(_raw_edges))
        for edge in _raw_edges:
            flat_edges.add((edge['src'],edge['dest'],edge['taxonomy_url'][0].upper().replace('#',''),1))
        raw_nodes = _raw_nodes
    print(len(flat_edges))
    # ---------- 1. scan raw nodes ---------------------------------------
    for n in tqdm(raw_nodes, desc = 'parsing nodes'):
        props = n.get("properties", {})

        # pick an image ---------------------------------------------------
        img = None
        candidates = []

        # (1) single field
        if props.get("image"):
            candidates.append(props["image"])

        # (2) list field:  ["http…", "https…", …]  or  [{"url":…}, …]
        imgs = props.get("images")
        if isinstance(imgs, (list, tuple)):
            for itm in imgs:
                if isinstance(itm, str):
                    candidates.append(itm)
                elif isinstance(itm, dict):                       # e.g. {"url": …}
                    for key in ("url", "src", "link"):
                        if key in itm:
                            candidates.append(itm[key])
                            break

        # choose the first candidate that *looks* like an external image
        for url in candidates:
            if isinstance(url, str) and url.startswith(("http://", "https://")):
                img = url
                break
        
        if img and 'noimage' in img.lower():
            img = None
              # skip the node – nothing embeddable                       # must have usable URL
        # keyword filter --------------------------------------------------
        blob = " ".join(str(v).lower() for v in props.values() if isinstance(v, str))
        if whole == False:
            if not any(g in blob for g in GOOD):   continue
            if     any(b in blob for b in BAD):    continue

        # node id & build -------------------------------------------------
        oid = str(n.get("uuid") or n.get("id"))
        if len(n.get('taxonomy_url')) > 0:
            tax = n.get('taxonomy_url')[0]
        else:
            tax = '#Artefact'
        flat_nodes[oid] = {
            **props, "id": oid,
            "label": props.get("name") or n.get("label") or "?",
            "image": img,
            "taxonomy_url": tax,
            "blob" : blob
        }

        # keyword nodes & edges ------------------------------------------
        for kw in GOOD:
            if kw in blob:
                kid = KW_TAG + kw
                flat_nodes.setdefault(kid,
                    {"id": kid, "label": kw, "image": PLACEHOLDER})
                flat_edges.add((oid, kid,"HAS_CATEGORY",1))
        

    
    _flat_edges = set(x for x in flat_edges if len(x) == 4)
    print(len(_flat_edges))




    # ---------- 2. merge with existing graph.json -----------------------
    out_path = pathlib.Path(outfile)
    out_path.parent.mkdir(exist_ok=True)

    # if out_path.is_file():
    #     try:
    #         g = json.loads(out_path.read_text("utf-8"))
    #         for n in g.get("nodes", []):
    #             flat_nodes.setdefault(str(n["id"]), n)
    #         for e in g.get("edges", []):
    #             _flat_edges.add(e)
    #     except json.JSONDecodeError:
    #         print("⚠  existing graph.json corrupt – starting fresh")

    # ---------- 3. write -------------------------------------------------
    out_path.write_text(json.dumps(
        {"nodes": list(flat_nodes.values()),
         "edges": [{"from": s, "to": t, "type": k,'weight':w} for s, t, k, w in _flat_edges]},
        ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"Saved {len(flat_nodes):,} nodes / {len(flat_edges):,} edges → {out_path}")


# ----------------------------------------------------------------------
# 2.  CLI usage:  python -m src.ingest  processed_data/total.json
# ----------------------------------------------------------------------
if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\rgiovanelli.IIT\Downloads\gui_aikogam\data"
    data_path = sys.argv[2] if len(sys.argv) >= 2 else False
    whole = sys.argv[3] if len(sys.argv) >= 3 else False
    run(data_folder=path,whole=whole,data_path=data_path)

# %%
with open(r'../data/graph.json','r',encoding='utf-8') as f:
    data = json.load(f)
#%%

base_path = Path(r'C:\Users\rgiovanelli.IIT\Downloads\gui_aikogam\project_images')
existing_uuid = set()
for no in data['nodes']:
    existing_uuid.add(no['id'])

for _,x in enumerate(os.listdir(Path('../project_images'))):
    url = str(Path(f'{base_path}/{x}'))
    node = {'name': f'Image {x}',
            'id': f'{_}_image{x}frompilot',
            'label':f'Image {x} {_}',
            'image': url,
            'taxonomy_url': '#Artefact',
            'blob':str(x)}
    print(node)
    
    if node['id'] not in existing_uuid:
        data['nodes'].append(node)
        existing_uuid.add(node['id'])

with open(r'../data/graph.json','w') as f:
    json.dump(data,f,indent=2)

    

# MIN_SIDE  = 64     # px – skip tiny icons

# for x in os.listdir('./project_images'):
#     with Image.open(path) as im:
#         im = im.convert("RGB")          # force RGB
#         if min(im.size) < MIN_SIDE:     # resolution filter
#             continue
        
# %%
