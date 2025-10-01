#%%
from __future__ import annotations
import json
import sys
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
import requests
import json5  # pip install json5
from bs4 import BeautifulSoup
from tqdm import tqdm
from fake_useragent import UserAgent
import psutil
import os
import numpy as np
from src import config as C

def run(source_url,prefix):
    def calculate_ram_usage(ram_estimation):
        if ram_estimation == True:
            # Get the process ID (PID) of the current Python script
            pid = os.getpid()

            # Get the memory usage of the process
            process = psutil.Process(pid)
            memory_info = process.memory_info()

            # Convert memory usage from bytes to megabytes for readability
            memory_usage_mb = memory_info.rss / 1024 / 1024


            if memory_usage_mb:
                return memory_usage_mb
            else:
                memory = ''
                return memory

    def update_ram_list(ram_list=[],ram_estimation=True):
        if ram_list:
            temp_ram_list = ram_list
        else:
            temp_ram_list = []
        if ram_estimation == True:
            current_usage = calculate_ram_usage(ram_estimation)
            temp_ram_list.append(current_usage)

            if len(temp_ram_list) == 1:
                print('Starting RAM: ' + str(current_usage) + ' MB')
            return temp_ram_list

    def calculate_max_ram(ram_estimation,manifest,ram_list):
        if ram_estimation == True:
            print('Last RAM: ' + str(ram_list[-1]) + ' MB')
            numbers = np.array(ram_list)
            numbers = numbers.astype(float)
            max = np.max(numbers)
            mean = np.mean(numbers)
            factor = 0.3
            weighted_max = round(max+(factor*mean),2)
            manifest['max_estimated_ram_usage'] = f"{str(weighted_max)} MB"
        else:
            weighted_max = ''
            manifest['max_estimated_ram_usage'] = weighted_max

        return manifest,weighted_max






    def split_camel_case(string):
        split_string = re.sub('([a-z])([A-Z])', r'\1 \2', string)
        return split_string

    def scrape_metadata(url):
        """
        Scrapes and collects metadata from a given page URL, then appends the metadata dictionary to a list.

        Args:
            url (str): The URL of the page to scrape metadata from.
        """
        page = requests.get(url, headers=get_random_headers())
        soup = BeautifulSoup(page.content, "html.parser")

        meta_tags = soup.find_all('meta')
        metadata_dict = {}
        for tag in meta_tags:

            if 'name' in tag.attrs:
                name = f'{tag.attrs['name']}'
                content = tag.attrs.get('content')
                if content:
                    if name not in metadata_dict:
                        metadata_dict[name] = []
                        metadata_dict[name].append(content)
            elif 'property' in tag.attrs:
                property = f'{tag.attrs['property']}'
                content = tag.attrs.get('content')
                if content:
                    if property not in metadata_dict:
                        metadata_dict[property] = []
                    metadata_dict[property].append(content)
            elif 'charset' in tag.attrs:
                content = tag.attrs.get('charset','')
                if content:
                    metadata_dict['charset'] = content

        metadata_dict.update({'url': url})
        metadata_dict.update({'title': soup.find('title').string})

        return metadata_dict

    def saveJson(file,path,mode='w'):
        with open(path,mode) as f:
            json.dump(file,f,indent=4)
        return file

    def openJson(path,mode='l'):
        if os.path.isfile(path):
            with open(path,'r',encoding='utf-8') as f:
                file = json.load(f)
        else:
            if mode == 'l':
                file = []
            elif mode == 'd':
                file = {}
            elif mode == 'map':
                file = {"Objects":[],"ObjectProperties":[]}

        return file

    def log_status(status,filename,mode='a'):
        """
        Logs the current status of the scraper, including time and status message, to a JSON file.

        Args:
            status (str): A status message indicating the current activity or state of the scraper.
        """
        t = time.localtime()
        time_and_date = time.strftime('%b-%d-%Y_%H-%M-%S', t)
        with open(filename, mode) as file:
            file.write(str(time_and_date) + ": " + status + "\n")

    # generates random user-agents for requests sent to the host server
    def get_random_headers():
        """
        Generates random HTTP headers for requests to simulate different user agents.

        Returns:
            dict: A dictionary containing the 'User-Agent' header with a randomly selected user agent string.
        """
        ua = UserAgent()
        headers = {'User-Agent': ua.random}
        return headers


    def generate_uuid(prefix, s):
        """
        Generates a static, unique identifier for an object based on its permanent URL.

        Args:
            prefix (str): A prefix to prepend to the generated UUID.
            s (str): The input string from which to generate the UUID, usually the object's URL.

        Returns:
            str: A unique identifier string with the specified prefix.
        """
        h = hashlib.new('sha256')
        h.update(s.encode())
        hx = h.hexdigest()
        return prefix + str(int(hx, base=16))[:15]

    def find_word_with_boundaries(word,string):
        pattern = r'\b' + re.escape(word) + r'\b'
        if re.search(pattern,string,re.IGNORECASE):
            return(word)
    def find_patterns(keywords, category, dictionary, string):
        # Split the string into parts based on new lines.
        parts = string.split('\n')

        # Construct a regex pattern that matches any of the keywords.
        # This pattern accounts for keywords that end with punctuation by not enforcing word boundaries for them.
        pattern_parts = [f"{re.escape(keyword)}(?!\\w)" if keyword[-1] in ".," else f"\\b{re.escape(keyword)}\\b" for
                        keyword in keywords]
        pattern = re.compile("|".join(pattern_parts), re.IGNORECASE)

        # Search for any of the keywords in each part of the string.
        for part in parts:
            if pattern.search(part):
                dictionary[category] = part
                break
        else:
            # If no keywords were found in any part, set the category to an empty string.
            dictionary[category] = ''

        return dictionary
    ###############################################################################
    # Constants & paths
    ###############################################################################

    SRC_DIR = Path(__file__).resolve().parent
    DATA_DIR = SRC_DIR / "scraped_data"
    DATA_DIR.mkdir(exist_ok=True)
    HEADERS = get_random_headers()
    #%%
    ###############################################################################
    # Helper functions
    ###############################################################################


    def brace_extract(js: str, anchor: str) -> str:
        """Return the JSON‑ish text immediately to the right of *anchor* =.
        A mini brace‑counter so we don’t truncate when nested objects/arrays appear.
        """
        m = re.search(rf"{re.escape(anchor)}\s*=", js)
        if not m:
            raise RuntimeError(f"anchor '{anchor}' not found")
        i = js.find("{", m.end())
        if i == -1:
            raise RuntimeError("opening brace not found")
        depth = 0
        in_str = False
        esc = False
        for j, ch in enumerate(js[i:], start=i):
            if in_str:
                esc = ch == "\\" and not esc
                if ch == '"' and not esc:
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        return js[i : j + 1]
        raise RuntimeError("matching closing brace not found")


    def fetch(url: str, *, timeout: int = 15) -> str:
        """Simple GET with requests (sync)."""
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r.text

    ###############################################################################
    # Main logic (synchronous)
    ###############################################################################

        # ------------------------------------------------------------------ config
    start_time = time.time()
    _ram_list = update_ram_list()
    finalised_objects = []
    finalised_rels = []
    log_errors_path = C.LOG_ERRORS
    log_status_path = C.LOG_FILE
    with open(C.ONTOLOGY) as f:
        # Process each line to split camel case words and remove unnecessary characters
        ontology = {line.replace('\t','').replace('\n',''):split_camel_case(line.replace('\t','').replace('\n','')) for line in f}
    tool_id = f"{prefix.lower()}_scraper"
    datasource_id = f"{prefix.lower()}_auction"
    locations = []


    with open(C.ONTOLOGY) as f:
        # Process each line to split camel case words and remove unnecessary characters
        ontology = {line.replace('\t','').replace('\n',''):split_camel_case(line.replace('\t','').replace('\n','')) for line in f}



    event_id = source_url.rstrip("/").split("-")[-1]

    uuids_path = SRC_DIR / f"existing_uuids_CHR_{event_id}.json"
    existing_uuids = set()
    # -------------------------------------------------------------- load page
    html = fetch(source_url)
    soup = BeautifulSoup(html)

    script_tag = soup.find("script", string=lambda s: s and "window.chrComponents.auction" in s)
    if script_tag is None:
        raise RuntimeError("auction component not found in page")

    auction_json_text = brace_extract(script_tag.string or "", "window.chrComponents.auction")
    event_data = json5.loads(auction_json_text)

    # ------------------------------------------------------- event basics
    event_api = (
        "https://www.christies.com/api/discoverywebsite/auctionpages/lotsearch"
        f"?language=en&SaleId={event_id}"
    )
    event_uuid = generate_uuid(prefix, event_api)

    end_raw = event_data["data"]["auction_status"].get("end_date", "")
    end_dt = (
        datetime.fromisoformat(end_raw.replace("Z", "+00:00")) if end_raw else None
    )
    is_closed = (end_dt < datetime.now(timezone.utc)) if end_dt else None

    event_type = event_data["data"].get("event_type_txt", "").lower()
    if "online" in event_type:
        taxonomy_url = ["#OnlineAuction", "#Event"]
        tax_prop = "#hasOnlineAuction"
    else:
        taxonomy_url = ["#Auction", "#Event"]
        tax_prop = "#hasAuction"

    auction_props: Dict[str, Any] = {
        "original_id": event_data["data"].get("sale_id", ""),
        "title": event_data["data"].get("title", ""),
        "subtitle": "",
        "date": event_data["data"].get("start_date", ""),
        "startDate": event_data["data"].get("sale_start_date_time", ""),
        "endDate": event_data["data"].get("end_date", ""),
        "categories": "",
        "location": event_data["data"].get("location", ""),
        "overview": "",
        "total_realised": event_data["data"].get("total", ""),
        "type": event_type.title(),
        "isClosed": is_closed,
        "raw_data": event_data["data"],
    }
    if end_dt:
        auction_props["alternative_name"] = (
            f"Christie's, {auction_props['location']}, {auction_props['date']} {end_dt.year}"
        )

    auction_event = {
        "label": auction_props["title"],
        "uuid": event_uuid,
        "tool_id": tool_id,
        "source_url": source_url,
        "metadata": scrape_metadata(source_url),
        "datasource_id": datasource_id,
        "taxonomy_url": taxonomy_url,
        "properties": auction_props,
    }

    # ----------------------------------------------------------- lot list
    lot_json = json.loads(fetch(event_api))
    lots: List[Dict[str, Any]] = lot_json.get("lots", [])

    for lot in tqdm(lots, desc="Lots"):
        lot_url = lot["url"]
        lot_uuid = generate_uuid(prefix, lot_url)
        if lot_uuid in existing_uuids:
            continue

        try:
            lot_html = fetch(lot_url)
        except Exception as exc:  # noqa: BLE001
            log_status(f"{lot_url}: {exc}", log_errors_path)
            continue

        soup_lot = BeautifulSoup(lot_html)
        raw = lot.copy()

        # ------------------------ specialist node ---------------------
        specialist_node = None
        section = soup_lot.find("section", class_="chr-specialist-info")
        if section and (name_el := section.select_one(".chr-specialist-info__name")):
            spec_dict = {
                    "name": name_el.get_text(strip=True),
                    "category": section.select_one(".chr-specialist-info__category").get_text(strip=True) if section.select_one(".chr-specialist-info__category") else "",
                    "email": section.select_one(".chr-specialist-info__contacts--email").get_text(strip=True) if section.select_one(".chr-specialist-info__contacts--email") else "",
                    "phone": section.select_one(".chr-specialist-info__contacts--phone").get_text(strip=True) if section.select_one(".chr-specialist-info__contacts--phone") else "",
                }
            spec_uuid = re.sub(r"\W+", "", spec_dict["name"]).lower() + f"_{datasource_id}"
            specialist_node = {
                    "label": spec_dict["name"],
                    "uuid": spec_uuid,
                    "tool_id": tool_id,
                    "source_url": lot_url,
                    "datasource_id": datasource_id,
                    "taxonomy_url": ["#Expert", "#Specialist"],
                    "properties": spec_dict,
                }

        # --------------------- text sections & heuristics -------------
        raw.update({k: "" for k in ("details", "provenance", "exhibited", "literature", "lot_essay", "special_notice", "sale_notice")})
        mapping = {
                "details": "details",
                "provenance": "provenance",
                "exhibited": "exhibited",
                "literature": "literature",
                "lot essay": "lot_essay",
                "special notice": "special_notice",
                "sale notice": "sale_notice",
            }
        for el in soup_lot.find_all(string=lambda t: any(h in t.lower() for h in mapping)):
            key = next((mapping[h] for h in mapping if h in el.lower()), None)
            if not key:
                continue
            content = el.parent.find_next().get_text("\n", strip=True) if el.parent.find_next() else ""
            raw[key] = content

            # heuristics
        find_patterns(
            ["height", "width", "h.", "w.", "size", "high", "wide", "long", "diameter"],
                "size",
                raw,
                raw["details"],
            )
        find_patterns(
                ["century", "B.C.", "A.D.", "millennium", "dynasty", "era"],
                "year",
                raw,
                raw["details"],
            )

        lot_description = f"{raw.get('description_txt', '')} {raw.get('lot_essay', '')}".strip()
        lot_closed = raw.get("is_auction_over", False)

        properties = {
                "original_id": raw.get("object_id", ""),
                "lot_number": raw.get("lot_id_txt", ""),
                "title": raw.get("title_primary_txt"),
                "subtitle": f"{raw.get('title_secondary_txt', '')} {raw.get('title_tertiary_txt', '')}".strip(),
                "consigner_information": raw.get("consigner_information", ""),
                "description": lot_description,
                "image": raw.get("image", {}).get("image_src", ""),
                "estimates": raw.get("estimate_txt", ""),
                "price_realised": raw.get("price_realised_txt", ""),
                "current_bid": raw.get("current_bid_txt", ""),
                "details": raw["details"],
                "provenance": f"{raw.get('provenance', '').strip(' .;')}; {raw.get('consigner_information', '')}".strip(),
                "exhibited": raw["exhibited"],
                "literature": raw["literature"],
                "special_notice": raw["special_notice"],
                "size": raw.get("size", ""),
                "year": raw.get("year", ""),
                "isClosed": lot_closed,
                "raw_data": raw,
            }

            # taxonomy detection
        taxonomy_url = {"#Artefact"}
        def find_word_with_boundaries(word,string):
            pattern = r'\b' + re.escape(word) + r'\b'
            if re.search(pattern,string,re.IGNORECASE):
                return(word)

        
        for field in ("description", "title"):
            text = properties.get(field, "")
            taxonomy_url.update(
                    f"#{key}" for key, value in ontology.items() if find_word_with_boundaries(value, text)
                )

        lot_object = {
                "label": properties.get("title", ""),
                "uuid": lot_uuid,
                "tool_id": tool_id,
                "source_url": lot_url,
                "metadata": scrape_metadata(lot_url),
                "datasource_id": datasource_id,
                "taxonomy_url": list(taxonomy_url),
                "properties": properties,
            }

            # relationships
        current_event_rel = (lot_uuid, "#hasEvent", auction_event["uuid"])
        finalised_rels.append(current_event_rel)
        properties["currentEvent"] = current_event_rel

        if specialist_node:
            expert_rel = (lot_uuid, "#hasExpert", specialist_node["uuid"])
            finalised_rels.append(expert_rel)
            if specialist_node["uuid"] not in existing_uuids:
                finalised_objects.append(specialist_node)
                existing_uuids.add(specialist_node["uuid"])

            # add lot node
        finalised_objects.append(lot_object)
        existing_uuids.add(lot_uuid)

        # --------------------------------------------------------------- persist
        DATA_DIR.mkdir(exist_ok=True)

        obj_path = DATA_DIR / f"CHR_objects_{event_id}.json"
        rel_path = DATA_DIR / f"CHR_relationships_{event_id}.json"

        saveJson(finalised_objects + [auction_event], obj_path)
        saveJson(finalised_rels + [("christies", tax_prop, auction_event["uuid"])], rel_path)
        saveJson(list(existing_uuids), uuids_path)

        elapsed_min = (time.time() - start_time) / 60
        log_status(
            f"Finished sale {event_id} – {len(lots)} lots scraped in {elapsed_min:.2f} min",
            log_status_path,
        )
    # --------------------------------------------------------------- persist
    DATA_DIR.mkdir(exist_ok=True)
    obj_path = DATA_DIR / f"CHR_objects_{event_id}.json"
    rel_path = DATA_DIR / f"CHR_relationships_{event_id}.json"
    saveJson(finalised_objects + [auction_event], obj_path)
    saveJson(finalised_rels + [("christies", tax_prop, auction_event["uuid"])], rel_path)
    saveJson(list(existing_uuids), uuids_path)

    elapsed = (time.time() - start_time) / 60
    log_status(
        f"Finished sale {event_id} – {len(lots)} lots in {elapsed:.1f} min",
        log_status_path,
    )

###############################################################################
# Entry point
###############################################################################
#%%
if __name__ == "__main__":
    
    prefix = sys.argv[1] if len(sys.argv) > 1 else input('PREFIX')
    url = sys.argrv[2] if len(sys.argv) > 2 else input('URL')
    run(url,prefix)


# %%
