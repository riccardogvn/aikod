#%%
from __future__ import annotations            # optional, but nice
import json, pathlib, sys
from tqdm import tqdm
#%%
from src import config as C
#%%
from src.utils import openJson
#%%
import os
import json
import tkinter as tk
from tkinter import filedialog
import json, pathlib
import os                     # <- mgclient for SSL flag


#%%
def selectFile(title='Select the file with objects'):
    root = tk.Tk()
    root.withdraw()
    p_objects = filedialog.askopenfilename(title=title)
    return p_objects
#%%
def generateNodes(path):
    rels = False
    nodes = False
    p_objects = selectFile()
    p_ = p_objects.split('/')[-1].split('_')[0]

    with open(p_objects,'r',encoding='utf-8') as f:
        data = json.load(f)
    if 'objects' in p_objects:
        r_objects = selectFile(title='Select the file with relationships')
        if r_objects:
            with open(r_objects,'r',encoding='utf-8') as f:
                rels = json.load(f)
            nodes = data.copy()

    if nodes:
        with open(f'{path}/{p_}_objects.json','w') as f:
            json.dump(nodes,f,indent=4)
        with open(f'{path}/{p_}_relationships.json','w') as f:
            json.dump(rels,f,indent=4)
        return nodes, rels
    
    else:
        nodes = []
        rels = []
        for j in data:
            if isinstance(j,dict):
                if 'src' in j:
                    rels.append(j)
                elif 'uuid' in j:
                    nodes.append(j)
            if isinstance(j, list):
                rels.append(j)
        with open(f'{path}/{p_}_objects.json','w') as f:
            json.dump(nodes,f,indent=4)
        with open(f'{path}/{p_}_relationships.json','w') as f:
            json.dump(rels,f,indent=4)

        
        return nodes,rels
#%%
from sys import getsizeof as gs
def nodesFromPath(folder_path):
    all_dicts = []
    all_ids = set()
    batch = 0
    if len(os.listdir(folder_path)) == 0:
        folder_path = 'data'

    
    for file in tqdm(os.listdir(folder_path),desc='collecting files'):
        full_filename = "%s/%s" % (folder_path,file)
        if 'npy' in full_filename:
            continue
        if 'graph.json' in full_filename:
            continue
        try:
            datum = openJson(full_filename)
        except:
            continue
        for x in datum:
            if not isinstance(x,dict):
                continue
            if 'src' in x:
                continue
            if 'uuid' in x:
                if x['uuid'] not in all_ids:
                    all_ids.add(x['uuid'])
                    all_dicts.append(x)
        size = gs(all_dicts)
        if size > 658532.8:
            print(f'finalising nodes batch {batch}')

            finalname = "%s/%s" % ('data',f'total_{batch}.json')
            with open(finalname,'w') as f:
                json.dump(all_dicts,f,indent=2)
            batch += 1
            all_dicts = []
    print('finalising nodes')
    finalname = "%s/%s" % ('data',f'total_{batch}.json')
    with open(finalname,'w') as f:
        json.dump(all_dicts,f,indent=2)



    
    for file in tqdm(os.listdir(folder_path),desc='removing files'):
        full_filename = "%s/%s" % (folder_path,file)

        os.remove(file)
    return all_dicts

# ----------------------------------------------------------------------
# 2.  CLI usage:  python -m src.ingest  processed_data/total.json
# ----------------------------------------------------------------------
if __name__ == "__main__":
    generateNodes('preprocessed_data')

# %%
