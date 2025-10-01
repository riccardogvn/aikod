# src/config.py
from pathlib import Path
import json

ROOT       = Path(__file__).resolve().parent.parent
DATA_DIR   = ROOT / "data"
IMG_DIR    = DATA_DIR / "imgs"
ORIG_FILE = DATA_DIR / "total.json"
GRAPH_JSON = DATA_DIR / "graph.json"
EMB_FILE   = DATA_DIR / "embeddings.npy"
HASH_FILE  = DATA_DIR / "embeddings.phash.npy"
IDS_FILE   = DATA_DIR / "embeddings.ids.npy"     #  ← add this line

STATIC_DIR = ROOT / "static"

CLIP_MODEL = "clip-ViT-B-32"
ALLOWED_KEYWORDS = ['thracia', 'dacia', 'thrace', 'Southeastern Europe','cucuteni', 'romania', 'getae', 'trypillia', 'tripolie', 'carpathia', 'copper age', 'neolithic', 'statutette', 'prehistoric', 'idol', 'vinca'] 
NOT_ALLOWED_KEYWORDS = ['roman','yoruba','pre-columbian',
'mezcala','baluchistan','nabatean','indus','scandinavian mesolithic','liangzhu','danish flint',
'indus valley','danish neolithic','english neolithic','anasazi', 'greek', 'asian','near east', 'campanian', 'sardinian', 'egyptian', 'syria', 'greece', 'thessaly', 'apulian', 'coptic', 'persian', 'amlash', 'iberian', 'corinthian', 'mycenaean', 'villanova', 'villanovian', 'villanova', 'luristan', 'south arabian', 'attic', 'syro-hittite', 'hittite', 'fossil', 'palestinian', 'levantine', 'beotie', 'early dynastic', 'uruk', 'canaan', '18th century', 'porcelain', 'snuff', '19th century', '20th century', '17th century', '16th century', '15th century', 'signed', 'epoque directoire', 'espagne', 'spain', 'bonbonniere', 'cigar', 'austrian', 'botticelli', 'drageoir', 'louis xvi', 'luigi xvi', 'parfums', 'candelabre', 'cigar box', 'achaemenid', 'etruscan', 'french', 'bactrian', 'anatolian', 'hellenistic', 'phoenician', 'parthian', 'macedonian', 'islamic', 'dynasty', 'gilt', 'hyksos', 'byzantine', 'irish', 'ur iii', 'cycladic', 'sassanian', 'cypriot', 'ostrogothic', 'gothic', 'paris gold', 'paris empire style', 'anatolia', 'vienna gold', 'mesopotamian', 'mycenean'] 
# ALLOWED_KEYWORDS = ['cartonnage','palmyra','egyptian','egypt','terra sigillata']
# NOT_ALLOWED_KEYWORDS = ['empire style','futuristic']
GOOD_WORDS    = [w.lower() for w in ALLOWED_KEYWORDS]
BAD_WORDS     = [w.lower() for w in NOT_ALLOWED_KEYWORDS]

SIM_THRESHOLD = 0.92  # cosine
LOG_ERRORS = "src/logs/SOT_error_log.log"
LOG_FILE = "src/logs/SOT_status.log"
ONTOLOGY = 'src/onto.txt'
    