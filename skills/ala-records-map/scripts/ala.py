#!/usr/bin/env python3
"""Read-only lookups of one museum's records in the Atlas of Living Australia (ALA).

Standard library only. No keys. Nothing here writes to ALA or to any museum system.
The museum is set by profile.json (found in ../assets/, or given with --profile).
Run `python3 ala.py -h` for the commands, and `python3 ala.py <command> -h` for each.
Output is JSON. Every result carries a `source` block for the answer's source line.
Add --urls-only before the command to print the URLs it would call, without calling them.
"""
import argparse, csv, datetime, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

VERSION = "0.2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
UA = "ala-collection-skills/%s (read-only; Python urllib)" % VERSION

# The ALA API gateway answers first; biocache-ws is the fallback (a public project found
# biocache-ws refusing GitHub's runners in October 2026 while the gateway answered).
SEARCH = ["https://api.ala.org.au/occurrences/occurrences/search",
          "https://biocache-ws.ala.org.au/ws/occurrences/search"]
NAMES = "https://api.ala.org.au/namematching/api/search"
INTERSECT = "https://spatial.ala.org.au/ws/intersect/"
COLLECTORY = "https://collections.ala.org.au/ws/dataResource/"
UI_SEARCH = "https://biocache.ala.org.au/occurrences/search"
UI_RECORD = "https://biocache.ala.org.au/occurrences/"
NNTT = "https://services2.arcgis.com/rzk7fNEt0xoEp3cX/arcgis/rest/services/NNTT_Custodial_AGOL/FeatureServer"
QLD = "https://spatial-gis.information.qld.gov.au/arcgis/rest/services/"

PAGE = 100      # larger pages return HTTP 503 (checked 5 December 2026)
WINDOW = 5000   # ALA returns no records past startIndex 5000, silently, with status OK (checked 5 December 2026)

# Area filters work only on layers ALA has indexed on the records. Checked 5 December 2026 against the
# 915,565 QM records: IBRA 7 (cl1048, cl1049) 544,876; LGA 2023 (cl11170) 543,677; drainage 2021 (cl11161)
# 543,677; CAPAD 2022 terrestrial (cl11219) 201,475; IPAs 2025 (cl11226) 31,798. The newer IBRA 7.1
# (cl11015, cl11016) and LGA 2025 (cl11014) layers were on fewer than 1,000 records, so filtering on
# them silently undercounts. Place context uses the same layers, so its names can be used as area filters.
PLACE_LAYERS = ["cl11219", "cl11226", "cl1048", "cl1049", "cl11161", "cl1059", "cl11170", "cl2125"]
AREA_LAYERS = {"protected": "cl11219", "ipa": "cl11226", "ibra": "cl1048", "ibra-sub": "cl1049",
               "lga": "cl11170", "drainage": "cl11161"}
FL = ("id,catalogNumber,raw_catalogNumber,raw_scientificName,scientificName,scientificNameAuthorship,"
      "raw_scientificNameAuthorship,taxonRank,vernacularName,class,order,family,subfamily,genus,typeStatus,"
      "raw_typeStatus,recordedBy,eventDate,year,locality,stateProvince,country,decimalLatitude,decimalLongitude,"
      "coordinateUncertaintyInMeters,sensitive,dataGeneralizations,informationWithheld,collectionName,"
      "collectionUid,dataResourceUid,institutionUid,raw_institutionCode,multimedia,images,license,sex,preparations,"
      "identifiedBy,otherCatalogNumbers")

URLS_ONLY = False
CALLED = []

# ---------- Profile ----------


def load_profile(path=None):
    cands = [path, os.environ.get("ALA_PROFILE"), os.path.join(HERE, "..", "assets", "profile.json"),
             os.path.join(HERE, "..", "profiles", "qm", "profile.json")]
    for c in cands:
        if c and os.path.exists(c):
            with open(c, encoding="utf-8") as f:
                p = json.load(f)
            p["_dir"] = os.path.dirname(os.path.abspath(c))
            return p
    sys.exit(json.dumps({"error": "No profile.json found. Pass --profile <path>."}))


PROFILE = None


def base_q():
    return PROFILE["filter"]


def museum():
    return PROFILE["institution"]["name"]

# ---------- Time ----------


def now():
    t = datetime.datetime.now().astimezone()
    return {"text": "%d %s, %s %s" % (t.day, t.strftime("%B %Y"), t.strftime("%H:%M"), t.tzname()),
            "iso": t.isoformat(timespec="seconds")}


def local_date(iso_utc):
    """'2026-12-01T14:07:03.225Z' -> '2 December 2026, 00:07 AEST' in this computer's time zone."""
    try:
        s = iso_utc.replace("Z", "+00:00")
        s = re.sub(r"\.\d+", "", s)
        t = datetime.datetime.fromisoformat(s).astimezone()
        return "%d %s, %s %s" % (t.day, t.strftime("%B %Y"), t.strftime("%H:%M"), t.tzname())
    except Exception:
        return iso_utc


def ms_date(v):
    """ALA event dates come as milliseconds since 1970 at UTC midnight."""
    if isinstance(v, (int, float)):
        return (datetime.datetime(1970, 1, 1) + datetime.timedelta(milliseconds=v)).strftime("%Y-%m-%d")
    return v

# ---------- HTTP ----------


def http(url, params=None, timeout=60, tries=3):
    """GET JSON. Retries on 429 and 5xx; returns {"error": ...} on failure. Never raises."""
    if params:
        url += "?" + urllib.parse.urlencode(params, doseq=True)
    CALLED.append(url)
    if URLS_ONLY:  # an empty answer, so every later step still lists its URL
        return {"urls_only": True, "totalRecords": 0, "occurrences": [], "facetResults": []}
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": UA})
    err = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read()[:300].decode("utf8", "replace")
            err = {"error": "HTTP %s" % e.code, "detail": body, "url": url.split("?")[0]}
            if e.code not in (429, 500, 502, 503, 504):
                return err
        except Exception as e:  # refused, blocked by a sandbox, timeout, bad JSON
            err = {"error": "%s: %s" % (type(e).__name__, e), "url": url.split("?")[0]}
            if "Forbidden" in str(e) or "refused" in str(e).lower() or "not known" in str(e).lower():
                return err
        time.sleep(2 * (attempt + 1))
    return err


def search(fq=(), page_size=0, start=0, facets=None, flimit=30, foffset=0, extra=None, q=None, fl=FL, fsort="count"):
    """One biocache search. Each filter is its own fq (AND-joined filters lose ALA's CORS header)."""
    p = {"q": q or base_q(), "fq": list(fq), "pageSize": page_size, "startIndex": start}
    if page_size:
        p["fl"] = fl
    if facets:
        p.update(facets=facets, flimit=flimit, foffset=foffset, fsort=fsort)
    if extra:
        p.update(extra)
    r = None
    for host in SEARCH:
        r = http(host, p)
        if "error" not in r or URLS_ONLY:
            return r
    return r


def ui_link(fq=(), extra=None, q=None):
    p = {"q": q or base_q(), "fq": list(fq)}
    if extra:
        p.update(extra)
    # ALA's website hides "lower quality" records by default; the API does not. Without this the
    # link shows fewer records than the script counted (Salticidae holotypes: 78 against 83, 5 December 2026).
    p["disableAllQualityFilters"] = "true"
    return UI_SEARCH + "?" + urllib.parse.urlencode(p, doseq=True)


def facet_values(r):
    return [{"value": f.get("label"), "fq": f.get("fq"), "databased_records": f.get("count")}
            for fr in r.get("facetResults", []) for f in fr.get("fieldResult", [])]

# ---------- Source line ----------

_loaded = None


def last_loaded():
    """When ALA last loaded the museum's records: the lastLoadDate facet over the museum filter,
    plus the collectory's dataCurrency for each data resource in the profile."""
    global _loaded
    if _loaded is not None:
        return _loaded
    out = {}
    r = search(facets="lastLoadDate", flimit=10)
    vals = [v for v in facet_values(r) if v["value"] and v["value"] != "Not supplied"] if "error" not in r else []
    if vals:
        vals.sort(key=lambda v: v["value"])
        out["records_last_loaded"] = local_date(vals[-1]["value"])
        out["records_last_loaded_utc"] = vals[-1]["value"]
        if len(vals) > 1:
            out["records_first_of_load_dates"] = local_date(vals[0]["value"])
            out["load_dates_note"] = "%d different load dates among the museum's records" % len(vals)
    else:
        out["records_last_loaded"] = None
        out["note"] = "ALA did not return a load date."
    for dr in PROFILE.get("data_resources", []):
        c = http(COLLECTORY + dr["uid"])
        if "error" not in c:
            out.setdefault("collectory", []).append(
                {"data_resource": dr["uid"], "name": c.get("name"), "dataCurrency": c.get("dataCurrency"),
                 "lastChecked": c.get("lastChecked"), "licence": " ".join(x for x in (c.get("licenseType"), c.get("licenseVersion")) if x),
                 "citation": c.get("citation")})
    _loaded = out
    return out


WORDS = {"typeStatus": "type status", "recordedBy": "collector", "scientificNameAuthorship": "name author",
         "raw_scientificNameAuthorship": "name author as supplied", "stateProvince": "state", "collectionUid": "collection",
         "multimedia": "has", "decimalLatitude": "latitude", "cl11219": "protected area", "cl11226": "Indigenous Protected Area",
         "cl1048": "IBRA 7 region", "cl1049": "IBRA 7 subregion", "cl11170": "local government area (2023)",
         "cl11161": "drainage division", "catalogNumber": "registration number", "year": "year", "decade": "decade"}


def person_filters(a):
    """Filters for --collector and --author, which ALA can't match with a leading wildcard.
    Collector: text_recordedBy is tokenised, so a surname matches anywhere in the field, in any case.
    Author: a prefix match on the processed authorship, with and without the bracket that marks a
    name later moved to another genus. Co-authors named second ("Dodd & Girault") are not matched."""
    out = []
    for c in getattr(a, "collector", None) or []:
        out.append("text_recordedBy:%s" % c.strip())
    for au in getattr(a, "author", None) or []:
        au = au.strip().replace(" ", "\\ ")
        out.append("(scientificNameAuthorship:%s* OR scientificNameAuthorship:\\(%s*)" % (au, au))
    return out


def filters(a):
    return list(getattr(a, "fq", None) or []) + person_filters(a)


def describe(fq, extra=None):
    parts = []
    for f in fq:
        m = re.match(r"\(scientificNameAuthorship:(.+?)\* OR", f)
        if m:
            parts.append("name author begins %s (with or without brackets)" % m.group(1).replace("\\", ""))
            continue
        if f.startswith("text_recordedBy:"):
            parts.append("collector field contains %s" % f.split(":", 1)[1])
            continue
        neg = f.startswith("-")
        k, _, v = f.lstrip("-").partition(":")
        v = v.strip('"')
        if k == "collectionUid":
            v = next((c["name"] for c in PROFILE.get("collections", []) if c["uid"] == v), v)
        parts.append(("not " if neg else "") + "%s %s" % (WORDS.get(k, k), v if v != "*" else "(any value)"))
    if extra and "radius" in extra:
        parts.append("within %s km of %s, %s" % (extra["radius"], extra["lat"], extra["lon"]))
    return "; ".join(parts) or "all records"


def source(fq=(), extra=None, also=None):
    s = {"source": "Atlas of Living Australia, %s records (%s)" % (museum(), base_q()),
         "query_in_words": describe(fq, extra), "filters": [base_q()] + list(fq),
         "ala_link": ui_link(fq, extra), "retrieved": now()["text"], "retrieved_iso": now()["iso"],
         "ala_last_loaded": last_loaded(), "unit": PROFILE["wording"]["records_word"] + " on ALA, not specimens held"}
    if also:
        s["also_used"] = also
    s["markdown"] = source_markdown(s)
    return s


def source_markdown(s):
    """The source line, ready to paste as the last paragraph of an answer (caveats.md, "The source line")."""
    loaded = (s.get("ala_last_loaded") or {}).get("records_last_loaded") or "not returned by ALA"
    line = ("**Source:** %s. **Query:** %s ([open in ALA](%s)). **Retrieved:** %s. "
            "**ALA last loaded the museum's records:** %s. **Counts are of records on ALA, not specimens held.**"
            % (s["source"].replace("(%s)" % base_q(), "(`%s`)" % base_q()), s["query_in_words"], s["ala_link"], s["retrieved"], loaded))
    if s.get("also_used"):
        line += " Also used: %s." % "; ".join(s["also_used"])
    return line

# ---------- Records ----------


def row(o):
    o = dict(o)
    o.update(o.pop("otherProperties", None) or {})
    d = {}
    for k, v in o.items():
        if v in (None, "", []):
            continue
        if isinstance(v, list) and k not in ("images", "imageUrls"):
            v = "; ".join(str(x) for x in v)
        d[k] = v
    if "classs" in d:  # ALA's own spelling of the field
        d["class"] = d.pop("classs")
    if "uuid" not in d and "id" in d:
        d["uuid"] = d.pop("id")
    if "eventDate" in d:
        d["eventDate"] = ms_date(d["eventDate"])
    d["registration_number"] = d.get("raw_catalogNumber") or d.get("catalogNumber")
    imgs = o.get("images") or []
    d["ala_images"] = len(imgs)
    if imgs:
        d["ala_image_urls"] = ["https://images.ala.org.au/image/proxyImageThumbnailLarge?imageId=" + i for i in imgs[:6]]
    d.pop("images", None)
    d.pop("imageUrls", None)
    d["ala_link"] = UI_RECORD + d.get("uuid", "")
    raw, proc = d.get("raw_scientificName"), d.get("scientificName")
    d["name_differs"] = bool(raw and proc and raw.strip() != proc.strip())
    if d.get("sensitive") or d.get("dataGeneralizations") or d.get("informationWithheld"):
        d["location_generalised"] = True
    return d


def fetch_window(fq, limit, extra=None):
    """Up to `limit` records (at most WINDOW) for one filter set, PAGE at a time, in parallel."""
    from concurrent.futures import ThreadPoolExecutor
    first = search(fq, page_size=min(PAGE, limit), extra=extra)
    if "error" in first:
        return first, []
    total = first.get("totalRecords", 0)
    out = [row(o) for o in first.get("occurrences", [])]
    stop = min(total, limit, WINDOW)
    starts = list(range(PAGE, stop, PAGE))

    def page(s):
        return search(fq, page_size=min(PAGE, stop - s), start=s, extra=extra)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for r in ex.map(page, starts):
            if "error" in r:
                return r, out
            out += [row(o) for o in r.get("occurrences", [])]
    return total, out


SPLIT_FIELDS = ["decade", "year", "family", "genus", "scientificName"]


def fetch_all(fq, limit, extra=None, depth=0, notes=None):
    """Records past ALA's 5,000-record window, by splitting on decade, then year, then family..."""
    notes = notes if notes is not None else []
    head = search(fq, extra=extra)
    if "error" in head:
        return head, [], notes
    total = head.get("totalRecords", 0)
    if total <= WINDOW or limit <= WINDOW:
        t, recs = fetch_window(fq, limit, extra)
        return t, recs, notes
    if depth >= len(SPLIT_FIELDS):
        t, recs = fetch_window(fq, limit, extra)
        notes.append("Could not split %s finely enough; only the first %d records were read." % (describe(fq), WINDOW))
        return t, recs, notes
    field = SPLIT_FIELDS[depth]
    f = search(fq, facets=field, flimit=-1, extra=extra)
    if "error" in f:
        return f, [], notes
    out = []
    for v in facet_values(f):
        if len(out) >= limit:
            break
        t, recs, _ = fetch_all(list(fq) + [v["fq"]], limit - len(out), extra, depth + 1, notes)
        if isinstance(t, dict):
            return t, out, notes
        out += recs
    if depth == 0:
        notes.append("ALA serves at most %d records per search, so the request was split by %s." % (WINDOW, field))
    return total, out, notes


def write_csv(path, rows, src=None):
    cols = []
    for r in rows:
        for k, v in r.items():
            if k not in cols and not isinstance(v, (dict, list)):
                cols.append(k)
    with open(path, "w", newline="", encoding="utf-8") as f:
        if src:
            f.write("# Source: %s. Query: %s. Retrieved: %s. ALA link: %s\n" % (
                src["source"], src["query_in_words"], src["retrieved"], src["ala_link"]))
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return cols

# ---------- Names ----------


def name_check(name):
    name = re.sub(r"\s*\(=.*?\)", "", name or "").strip()
    if not name:
        return None
    r = http(NAMES, {"q": name})
    if "error" in r:
        return r
    if not r.get("success"):
        return {"queried": name, "matched": False,
                "note": "No match in ALA's name index. Check the Australian Faunal Directory (AFD) directly."}
    out = {"queried": name, "matched": True, "name_in_ala_index": r.get("scientificName"),
           "authorship": r.get("scientificNameAuthorship"), "rank": r.get("rank"), "family": r.get("family"),
           "match_type": r.get("matchType"),
           "queried_name_is": ("a synonym (%s) of the accepted name" % r["synonymType"]) if r.get("synonymType") else "the accepted name or a spelling of it",
           "taxon_id": r.get("taxonConceptID")}
    if r.get("taxonConceptID", "").startswith("https://biodiversity.org.au/afd/"):
        out["taxonomy"] = "AFD (Australian Faunal Directory), through ALA name matching"
    if r.get("issues") and r["issues"] != ["noIssue"]:
        out["issues"] = r["issues"]
    return out

# ---------- Regions and place ----------

_regions = None


def _in_ring(x, y, ring):
    inside, j = False, len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _polys(geom):
    return geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]


def region(lat, lon):
    """The museum's own collecting region for a point, from the profile's region file (if any)."""
    global _regions
    cfg = PROFILE.get("regions")
    if not cfg:
        return None
    if _regions is None:
        with open(os.path.join(PROFILE["_dir"], cfg["file"]), encoding="utf-8") as f:
            _regions = json.load(f)["features"]
    label = "%s (region file version %s)" % (cfg["label"], cfg.get("version", "?"))
    credit = cfg.get("credit")
    for f in _regions:
        if any(_in_ring(lon, lat, p[0]) and not any(_in_ring(lon, lat, h) for h in p[1:]) for p in _polys(f["geometry"])):
            p = f["properties"]
            return {"code": p["region_code"], "name": p["region_name"], "basis": "inside the region boundary", "source": label,
                    "credit": credit}
    best = None
    for f in _regions:
        for poly in _polys(f["geometry"]):
            for vx, vy in poly[0]:
                d = (vx - lon) ** 2 + (vy - lat) ** 2
                if best is None or d < best[0]:
                    best = (d, f["properties"])
    if best and best[0] ** 0.5 <= 0.25:
        return {"code": best[1]["region_code"], "name": best[1]["region_name"], "source": label, "credit": credit,
                "basis": "outside every boundary; the nearest region is within about 25 km (coast, island or sea). Treat as uncertain."}
    return {"code": None, "name": None, "basis": "outside the museum's collecting regions", "source": label, "credit": credit}


def arc_point(url, lat, lon):
    r = http(url + "/query", {"geometry": "%s,%s" % (lon, lat), "geometryType": "esriGeometryPoint", "inSR": 4326,
                               "spatialRel": "esriSpatialRelIntersects", "outFields": "*",
                               "returnGeometry": "false", "f": "json"})
    if "features" not in r:
        return None
    return [{k: v for k, v in f["attributes"].items() if v not in (None, "", " ")} for f in r["features"]]


def place(lat, lon):
    out = {"coordinates": [lat, lon], "retrieved": now()["text"], "layers": [], "services_failed": []}
    reg = region(lat, lon)
    if reg:
        out["museum_region"] = reg
    r = http(INTERSECT + ",".join(PLACE_LAYERS) + "/%s/%s" % (lat, lon))
    if isinstance(r, list):
        for x in r:
            v = (x.get("value") or "").strip()
            if v:
                out["layers"].append({"layer": x.get("layername"), "field": x.get("field"),
                                      "value": v.title() if v.isupper() else v, "service": "ALA spatial"})
    else:
        out["services_failed"].append({"service": "ALA spatial intersect", "error": r})
    if "qld" in PROFILE.get("state_services", []):
        loc = arc_point(QLD + "Boundaries/AdministrativeBoundaries/MapServer/2", lat, lon)
        if loc:
            out["qld_locality"] = {"locality": loc[0].get("locality"), "local_government": loc[0].get("lga"),
                                   "service": "Queensland Government spatial services (administrative boundaries)"}
        elif loc is None:
            out["services_failed"].append({"service": "Queensland localities"})
        re_ = arc_point(QLD + "Biota/VegetationManagement/MapServer/134", lat, lon)
        if re_:
            a = re_[0]
            out["qld_regional_ecosystem"] = dict({k: a[k] for k in ("re", "percent", "vm_status", "bd_status", "version") if k in a},
                                                 service="Queensland Government spatial services (vegetation management, regional ecosystems)")
        elif re_ is None:
            out["services_failed"].append({"service": "Queensland regional ecosystems"})
    nt = None
    for layer, label in ((5, "Native Title determination"), (7, "Registered Native Title claim"),
                         (8, "Native Title determination application (schedule)")):
        hits = arc_point("%s/%d" % (NNTT, layer), lat, lon)
        if hits:
            keys = ("Name", "Tribunal_ID", "Tribunal_No", "FC_No", "Status", "RT_Status", "Determination_Outcome",
                    "Outcome", "Determination_Type", "Appl_Type")
            nt = {"kind": label, "entries": [{k: h[k] for k in keys if k in h} for h in hits]}
            break
        if hits is None:
            nt = nt or {"kind": "not checked", "note": "The National Native Title Tribunal service did not answer for one or more registers."}
    out["native_title"] = dict(nt or {"kind": "none found", "note": "No determination, registered claim or scheduled application at this point."},
                               service="National Native Title Tribunal registers", is_advice=False)
    if not out["services_failed"]:
        del out["services_failed"]
    return out

# ---------- Shared registration numbers (ALA's duplicate fix) ----------


def fix_check():
    cfg = PROFILE.get("shared_numbers") or {}
    nums = cfg.get("check_numbers") or []
    if not nums:
        return {"checked": False, "note": "The profile lists no check numbers."}
    fq = ["catalogNumber:(%s)" % " OR ".join('"%s"' % n for n in nums)]
    r = search(fq, facets="catalogNumber", flimit=len(nums) + 5)
    if "error" in r:
        return {"checked": False, "error": r}
    counts = {v["value"]: v["databased_records"] for v in facet_values(r)}
    counts = {n: counts.get(n, 0) for n in nums}
    live = any(c > 1 for c in counts.values())
    return {"checked": True, "check_numbers": counts, "fix_live": live,
            "shared_number_caveat_applies": not live,
            "meaning": ("At least one number known to be shared now shows more than one record on ALA: ALA's duplicate fix looks live."
                        if live else "Every number known to be shared shows at most one record on ALA: ALA still shows one record per registration number, so other specimens under the same number may be hidden."),
            "duplicate_fix_observed_in_profile": cfg.get("duplicate_fix_observed")}

# ---------- Commands ----------


def norm_number(s):
    return re.sub(r"\s+", "", s.strip())


def cmd_lookup(a):
    num = norm_number(a.number)
    tries = [num] + ([num.upper()] if num.upper() != num else [])
    total, recs, used = 0, [], num
    for n in tries:
        total, recs = fetch_window(['catalogNumber:"%s"' % n], 50)
        if isinstance(total, dict):
            return {"error": "ALA did not answer", "detail": total, "urls": CALLED}
        if total:
            used = n
            break
    fq = ['catalogNumber:"%s"' % used]
    for r in recs:
        names = {}
        if r.get("raw_scientificName"):
            names["as_supplied"] = name_check(r["raw_scientificName"])
        if r.get("name_differs"):
            names["as_processed_by_ala"] = name_check(r["scientificName"])
        r["name_check"] = names
        try:
            lat, lon = float(r["decimalLatitude"]), float(r["decimalLongitude"])
            reg = region(lat, lon)
            if reg:
                if r.get("location_generalised"):
                    reg["basis"] += "; the coordinates are generalised, so this is the region of the generalised point"
                r["museum_region"] = reg
            if a.place:
                r["place_context"] = place(lat, lon)
                if r.get("location_generalised"):
                    r["place_context"]["warning"] = "Generalised coordinates: this describes the generalised point, not the collecting site."
        except (KeyError, ValueError):
            pass
    # The same number in other datasets that name the museum (e.g. image libraries, revisions).
    code = PROFILE["institution"].get("ala_institution_code")
    other = []
    if code:
        o = search(page_size=20, q='catalogNumber:"%s"' % used,
                   fq=["institutionCode:%s" % code, "-" + base_q()], fl=FL + ",dataResourceName")
        if "error" not in o:
            other = [{"registration_number": x.get("registration_number"), "scientificName": x.get("scientificName"),
                      "dataset": x.get("dataResourceName") or x.get("dataResourceUid"), "ala_link": x["ala_link"]}
                     for x in (row(y) for y in o.get("occurrences", []))]
    check = fix_check()
    notes = []
    if total == 0:
        notes.append("No record with this number in %s's data on ALA. It may not be databased, may not have reached ALA yet, "
                     "may be hidden behind a shared number, or may be written differently (ALA matches the number exactly, "
                     "including case)." % museum())
    if total > 1:
        colls = sorted({r.get("collectionName", "?") for r in recs})
        notes.append("%d records carry this number on ALA (%s). Ask which specimen is meant before using any values." % (total, ", ".join(colls)))
    if total == 1 and check.get("shared_number_caveat_applies"):
        notes.append("ALA shows one record per registration number at present. The museum may hold more than one specimen "
                     "under this number; this record may be only one of them.")
    for r in recs:
        if r.get("name_differs"):
            notes.append("%s: ALA has matched the supplied name '%s' to '%s'. The museum's own record may differ from both."
                         % (r["registration_number"], r["raw_scientificName"], r["scientificName"]))
        if r.get("location_generalised"):
            notes.append("%s: location generalised or withheld on ALA (%s)." % (
                r["registration_number"], r.get("dataGeneralizations") or r.get("informationWithheld") or "sensitive: " + str(r.get("sensitive"))))
    return {"registration_number": used, "records_on_ala": total, "records": recs,
            "same_number_in_other_datasets": other, "shared_number_check": check, "notes": notes,
            "source": source(fq, also=["ALA name matching (AFD taxonomy for animals)"])}


def caveats_for(cmd, out):
    """The caveats in caveats.md whose conditions this result meets, with plain wording to adapt."""
    m = museum()
    src = out["source"] if isinstance(out.get("source"), dict) else {}
    loaded = (src.get("ala_last_loaded") or {}).get("records_last_loaded") or "an unknown date"
    recs = out.get("records") or []
    c = [{"code": "C1", "say": "ALA copies the museum's records from the museum's own database from time to time, so recent "
                               "additions and corrections may not show yet. ALA last copied them on %s." % loaded}]
    if any(r.get("name_differs") for r in recs):
        c.append({"code": "C2", "say": "ALA checks each name against its own list of names, and here it shows a different name from "
                                       "the one the museum supplied (both are in the record). The museum's own record may differ from both."})
    gen = out.get("records_with_generalised_location") or 0
    if any(r.get("location_generalised") for r in recs) and cmd == "lookup":
        c.append({"code": "C3", "say": "ALA shows this location less precisely than it was recorded, usually to protect a sensitive "
                                       "species; quote dataGeneralizations from the record."})
    elif gen:
        c.append({"code": "C3", "say": "%d of these records have deliberately blurred locations. Records of sensitive species may be "
                                       "missing from this area, or wrongly placed in it." % gen})
    if "databased_records" in out or out.get("records_on_ala"):
        c.append({"code": "C4", "say": "This counts records %s has entered in its database and shared with ALA, not specimens in the "
                                       "museum. Much of the collection is not yet databased, so a low count doesn't mean the museum "
                                       "lacks material." % m})
    check = out.get("shared_number_check")
    if check is None and ("databased_records" in out or cmd == "lookup"):
        check = fix_check()
    if check and check.get("shared_number_caveat_applies"):
        c.append({"code": "C5", "say": "ALA shows one record for each registration number, but %s sometimes has more than one "
                                       "specimen under the same number. ALA may be showing only one of them." % m})
    if cmd in ("area", "near"):
        c.append({"code": "C6", "say": "Records without coordinates can't appear on a map or in an area search, so they are left out here."})
    c.append({"code": "C7", "first_answer_only": True,
              "say": "This reads public ALA data, not %s's own database, and records can contain errors. For a loan, a "
                     "visit or a publication, confirm with the museum." % m})
    return c


def cmd_count(a):
    fq = filters(a)
    r = search(fq)
    if "error" in r:
        return r
    out = {"databased_records": r.get("totalRecords"), "source": source(fq)}
    if a.of is not None:
        d = search(a.of)
        if "error" in d:
            return d
        out["of"] = {"query_in_words": describe(a.of), "databased_records": d.get("totalRecords"), "ala_link": ui_link(a.of)}
        if d.get("totalRecords"):
            out["percent"] = round(100.0 * r["totalRecords"] / d["totalRecords"], 1)
    return out


def cmd_facet(a):
    fq = filters(a)
    r = search(fq, facets=a.field, flimit=-1 if a.csv or a.all else a.limit, fsort=a.sort)
    if "error" in r:
        return r
    vals = facet_values(r)
    if not r.get("facetResults"):
        return {"error": "ALA returned no groups for field '%s'. Check the field name (camelCase, e.g. typeStatus, recordedBy, family, decade)." % a.field,
                "databased_records": r.get("totalRecords"), "source": source(fq)}
    out = {"grouped_by": a.field, "databased_records": r.get("totalRecords"), "groups_returned": len(vals), "source": source(fq)}
    missing = [v for v in vals if v["value"] == "Not supplied"]
    if missing:
        out["records_without_a_value"] = missing[0]["databased_records"]
    vals = [v for v in vals if v["value"] != "Not supplied"]
    if a.csv:
        write_csv(a.csv, [{"value": v["value"], "databased_records": v["databased_records"], "ala_filter": v["fq"]} for v in vals], out["source"])
        out["csv"] = a.csv
    elif not a.all and len(vals) >= a.limit:
        out["note"] = "Only the top %d groups were returned. Use --csv or --all for every group." % a.limit
    out["values"] = [{"value": v["value"], "databased_records": v["databased_records"]} for v in vals[: a.show]]
    return out


def cmd_records(a, extra=None, fq=None):
    fq = fq if fq is not None else filters(a)
    total, recs, notes = fetch_all(fq, a.max, extra)
    if isinstance(total, dict):
        return {"error": "ALA did not answer", "detail": total}
    src = source(fq, extra)
    out = {"databased_records": total, "records_fetched": len(recs), "source": src}
    if total > len(recs):
        notes.append("Only %d of %d records were read. Raise --max or narrow the question." % (len(recs), total))
    gen = sum(1 for r in recs if r.get("location_generalised"))
    if gen:
        out["records_with_generalised_location"] = gen
    out["records_with_coordinates"] = sum(1 for r in recs if r.get("decimalLatitude") not in (None, ""))
    if a.csv:
        out["csv_columns"] = write_csv(a.csv, recs, src)
        out["csv"] = a.csv
    show = ["registration_number", "scientificName", "raw_scientificName", "typeStatus", "family", "collectionName",
            "locality", "stateProvince", "recordedBy", "eventDate", "location_generalised"]
    out["records"] = [{k: r[k] for k in show if k in r} for r in recs[: a.show]]
    if notes:
        out["notes"] = notes
    return out


def resolve_area(layer, name, fq):
    """Exact area name, else the one name among areas holding the museum's records that contains every word."""
    area_fq = '%s:"%s"' % (layer, name)
    r = search(list(fq) + [area_fq])
    if "error" in r:
        return None, r
    if r.get("totalRecords") or URLS_ONLY:
        return name, None
    s = search([layer + ":*"], facets=layer, flimit=-1)
    names = [v["value"] for v in facet_values(s) if v["value"] != "Not supplied"]
    stop = {"national", "park", "conservation", "state", "forest", "reserve", "the", "of", "regional", "resources", "np", "area"}
    words = [w for w in re.findall(r"[a-z']+", name.lower()) if w not in stop]
    exact = [n for n in names if n.lower() == " ".join(words)]
    cands = exact or [n for n in names if words and all(w in n.lower() for w in words)]
    if len(cands) == 1:
        return cands[0], None
    return None, {"databased_records": 0, "area_asked": name,
                  "note": "No area of that exact name holds %s records on ALA. " % museum() +
                          ("Possible matches: " + ", ".join(sorted(cands)[:40]) + ". Ask which is meant." if cands else "No similar names found."),
                  "candidates": sorted(cands)[:40]}


def cmd_area(a):
    layer = AREA_LAYERS[a.layer]
    fq = filters(a)
    name, problem = resolve_area(layer, a.area, fq)
    if problem:
        problem["source"] = source(fq)
        return problem
    fq.append('%s:"%s"' % (layer, name))
    return area_or_near(a, fq, None, {"area_name_used": name, "layer": layer})


def cmd_near(a):
    extra = {"lat": a.lat, "lon": a.lon, "radius": a.radius}
    return area_or_near(a, filters(a), extra, {"centre": [a.lat, a.lon], "radius_km": a.radius})


def area_or_near(a, fq, extra, info):
    r = search(fq, facets=a.facet, flimit=a.limit, extra=extra) if a.facet else search(fq, extra=extra)
    if "error" in r:
        return r
    out = dict(info)
    out["databased_records"] = r.get("totalRecords")
    if a.facet:
        out["grouped_by"] = a.facet
        out["values"] = [{"value": v["value"], "databased_records": v["databased_records"]} for v in facet_values(r)]
    g = search(fq + ["sensitive:*"], extra=extra)
    if "error" not in g:
        out["records_with_generalised_location"] = g.get("totalRecords")
    out["source"] = source(fq, extra)
    if a.csv or a.show:
        rec = cmd_records(a, extra, fq)
        for k in ("records_fetched", "csv", "notes", "records"):
            if k in rec:
                out[k] = rec[k]
    return out


def cmd_place(a):
    return place(a.lat, a.lon)


def cmd_region(a):
    return {"coordinates": [a.lat, a.lon], "museum_region": region(a.lat, a.lon)}


def cmd_name(a):
    return {"source": "ALA name matching (AFD taxonomy for animals)", "retrieved": now()["text"],
            "results": [name_check(n) for n in a.name]}


def cmd_fixcheck(a):
    return {"shared_number_check": fix_check(), "retrieved": now()["text"]}


def cmd_about(a):
    r = search(facets="collectionUid", flimit=50)
    out = {"museum": museum(), "filter": base_q(), "profile_version": PROFILE.get("profile_version"),
           "script_version": VERSION}
    if "error" in r:
        out["error"] = r
        return out
    out["databased_records"] = r.get("totalRecords")
    names = {c["uid"]: c["name"] for c in PROFILE.get("collections", [])}
    out["collections"] = [{"collection": names.get(v["value"], v["value"]), "databased_records": v["databased_records"]}
                          for v in facet_values(r)]
    out["shared_number_check"] = fix_check()
    out["source"] = source([])
    return out


def cmd_map(a):
    tpl = os.path.join(HERE, "..", "assets", "map_template.html")
    if not os.path.exists(tpl):
        tpl = os.path.join(HERE, "map_template.html")
    pts, src_line = [], ""
    with open(a.csv, newline="", encoding="utf-8") as f:
        first = f.readline()
        if first.startswith("# "):
            src_line = re.sub(r"^Source:\s*", "", first[2:].strip())
        else:
            f.seek(0)
        for r in csv.DictReader(f):
            try:
                lat, lon = float(r.get("decimalLatitude") or ""), float(r.get("decimalLongitude") or "")
            except ValueError:
                continue
            yr = r.get("year") or (r.get("eventDate") or "")[:4]
            pts.append({"lat": lat, "lon": lon, "num": r.get("registration_number") or r.get("raw_catalogNumber") or r.get("catalogNumber") or "",
                        "name": r.get("scientificName") or r.get("raw_scientificName") or "",
                        "sup": r.get("raw_scientificName") if r.get("name_differs") == "True" else "",
                        "type": r.get("typeStatus", ""), "fam": r.get("family", ""), "col": r.get("collectionName", ""),
                        "loc": r.get("locality", ""), "date": r.get("eventDate") or "", "yr": int(yr) if str(yr).isdigit() else None,
                        "who": r.get("recordedBy", ""), "link": r.get("ala_link", ""),
                        "gen": r.get("location_generalised") == "True", "unc": r.get("coordinateUncertaintyInMeters", "")})
    if not pts:
        return {"error": "No rows with coordinates in " + a.csv}
    page = open(tpl, encoding="utf-8").read()
    for k, v in (("__TITLE__", html.escape(a.title)), ("__SUBTITLE__", html.escape(a.subtitle or "")),
                 ("__SOURCE__", html.escape(src_line or "Atlas of Living Australia, %s records" % museum())),
                 ("__MUSEUM__", html.escape(museum())), ("__DATE__", now()["text"]),
                 ("__POINTS__", json.dumps(pts, separators=(",", ":")).replace("</", "<\\/"))):
        page = page.replace(k, v)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(page)
    return {"map": a.out, "points_drawn": len(pts), "generalised_points": sum(p["gen"] for p in pts),
            "note": "The map needs the internet when opened (map tiles and the Leaflet library)."}


def people(x):
    x.add_argument("--collector", action="append", help="surname anywhere in the collector field")
    x.add_argument("--author", action="append", help="name author (prefix), e.g. Girault")


def main():
    global URLS_ONLY, PROFILE
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--profile", help="path to profile.json")
    p.add_argument("--urls-only", action="store_true", help="print the URLs that would be called, and call none")
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)

    x = s.add_parser("lookup", help="Every ALA record for one registration number, with names checked")
    x.add_argument("number"); x.add_argument("--place", action="store_true", help="add place context for the coordinates")
    x.set_defaults(fn=cmd_lookup)

    x = s.add_parser("count", help="Count records; with --of, also a percentage")
    x.add_argument("--fq", action="append", help="ALA filter, e.g. family:Salticidae (repeat for AND)"); people(x)
    x.add_argument("--of", action="append", help="filters for the whole the count is a share of (repeat)")
    x.set_defaults(fn=cmd_count)

    x = s.add_parser("facet", help="Grouped counts by any indexed field (family, typeStatus, recordedBy, decade, ...)")
    x.add_argument("field"); x.add_argument("--fq", action="append"); people(x)
    x.add_argument("--sort", default="count", choices=["count", "index"], help="largest first (count) or A to Z / oldest first (index)")
    x.add_argument("--limit", type=int, default=30); x.add_argument("--show", type=int, default=30)
    x.add_argument("--all", action="store_true", help="return every group"); x.add_argument("--csv")
    x.set_defaults(fn=cmd_facet)

    x = s.add_parser("records", help="List records (any number; past 5,000 the request is split)")
    x.add_argument("--fq", action="append"); people(x); x.add_argument("--max", type=int, default=500)
    x.add_argument("--show", type=int, default=25); x.add_argument("--csv"); x.set_defaults(fn=cmd_records)

    for name, fn, hlp in (("area", cmd_area, "Records from a named area (protected area, IBRA region, LGA, ...)"),
                          ("near", cmd_near, "Records within a radius of a point")):
        x = s.add_parser(name, help=hlp)
        if name == "area":
            x.add_argument("area"); x.add_argument("--layer", default="protected", choices=list(AREA_LAYERS))
        else:
            x.add_argument("lat", type=float); x.add_argument("lon", type=float)
            x.add_argument("--radius", type=float, default=10, help="kilometres (default 10)")
        x.add_argument("--fq", action="append"); people(x); x.add_argument("--facet"); x.add_argument("--limit", type=int, default=30)
        x.add_argument("--show", type=int, default=0); x.add_argument("--max", type=int, default=5000); x.add_argument("--csv")
        x.set_defaults(fn=fn)

    x = s.add_parser("place", help="Place context for a coordinate")
    x.add_argument("lat", type=float); x.add_argument("lon", type=float); x.set_defaults(fn=cmd_place)

    x = s.add_parser("region", help="The museum's collecting region for a coordinate")
    x.add_argument("lat", type=float); x.add_argument("lon", type=float); x.set_defaults(fn=cmd_region)

    x = s.add_parser("name", help="Check names against ALA's name index (AFD taxonomy for animals)")
    x.add_argument("name", nargs="+"); x.set_defaults(fn=cmd_name)

    x = s.add_parser("fixcheck", help="Is ALA showing more than one record for numbers known to be shared?")
    x.set_defaults(fn=cmd_fixcheck)

    x = s.add_parser("about", help="The profile, total records by collection, and when ALA last loaded them")
    x.set_defaults(fn=cmd_about)

    x = s.add_parser("map", help="Draw a CSV made by records/area/near as a single-file HTML map")
    x.add_argument("csv"); x.add_argument("out"); x.add_argument("--title", default="Museum records on ALA")
    x.add_argument("--subtitle"); x.set_defaults(fn=cmd_map)

    a = p.parse_args()
    URLS_ONLY = a.urls_only
    PROFILE = load_profile(a.profile)
    result = a.fn(a)
    if (isinstance(result, dict) and "error" in result and not URLS_ONLY
            and re.search(r"URLError|timed out|HTTP (403|5\d\d)|did not answer", json.dumps(result))):
        result["what_next"] = ("The script could not reach ALA. Follow 'Modes' in references/caveats.md: "
                               "mode B (rerun with --urls-only and fetch the URLs) only if you have a web fetch or browser tool; "
                               "if ALA answers that fetch with HTTP 403, go straight to mode C (links). Never estimate a figure.")
    if isinstance(result, dict) and "source" in result and not URLS_ONLY:
        result["caveats_to_state"] = caveats_for(a.cmd, result)
    if URLS_ONLY:
        result = {"urls_only": True, "urls": list(dict.fromkeys(CALLED)),
                  "note": "Nothing was called. Fetch these with a web tool, or open the ala_link in a browser."}
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
