"""Find and download free CC0 assets (HDRIs, PBR textures, models) so scenes are not built from nothing.

python fetch_asset.py search hdri "studio"            -> ids, names, categories (Poly Haven + ambientCG)
python fetch_asset.py search texture "concrete"
python fetch_asset.py search model "chair"
python fetch_asset.py get polyhaven:brown_photostudio_02 --res 2k
python fetch_asset.py get ambientcg:Concrete034 --res 2K
python fetch_asset.py list                            -> what is already in the library

Sources (both CC0: free for any use, no attribution needed, no account, no key):
- Poly Haven  api.polyhaven.com   HDRIs, textures, models (gltf + .blend)
- ambientCG   ambientcg.com/api/v3 materials (zip of maps), HDRIs, a few models
Files land in the library folder (BLENDER_MASTER_LIBRARY, default ~/.blender-master/library/<kind>/<source>/<id>/)
with manifest.json beside them (source URL, licence, files, md5 where given). A second `get` of the same asset
reuses the files. Prints one JSON line on stdout for the calling agent.

Normal maps: Blender wants OpenGL normals (Poly Haven nor_gl, ambientCG NormalGL); this script keeps those.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request
import zipfile

UA = "blender-master-skill/0.1 (asset fetch for local Blender renders)"
LIB = os.path.normpath(os.path.expanduser(os.environ.get("BLENDER_MASTER_LIBRARY", "~/.blender-master/library")))
KINDS = {"hdri": ("hdris", "hdri"), "texture": ("textures", "material"), "model": ("models", "3d-model")}


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def download(url, path, md5=None):
    if os.path.exists(path) and (not md5 or file_md5(path) == md5):
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    tmp = path + ".part"
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    if md5 and file_md5(tmp) != md5:
        os.remove(tmp)
        raise SystemExit(f"checksum mismatch for {url}")
    os.replace(tmp, path)
    return path


def file_md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def inside(base, rel):
    """Join a server-given relative path under base, refusing anything that escapes it."""
    p = os.path.normpath(os.path.join(base, rel))
    if not p.startswith(os.path.normpath(base) + os.sep):
        raise SystemExit(f"unsafe path from server: {rel}")
    return p


# ---------------------------------------------------------------------------------------------------------------
def _words(*texts):
    import re
    return [w for t in texts for w in re.split(r"[^a-z0-9]+", (t or "").lower()) if w]


def _hit(q, words):
    """Every query word must be a whole word in the asset's words (a plural or longer form counts: vase -> vases),
    never a fragment inside another word (mug must not match smugglers)."""
    return all(any(w == x or (x.startswith(w) and len(x) - len(w) <= 2) for x in words) for w in q)


def search(kind, query, limit=12):
    q = _words(query)
    out = []
    ph_type = KINDS[kind][0]
    try:
        assets = get_json(f"https://api.polyhaven.com/assets?type={ph_type}")
        for aid, a in assets.items():
            name_words = _words(aid, a.get("name", ""))
            all_words = name_words + _words(*a.get("categories", []), *a.get("tags", []))
            if _hit(q, all_words):
                out.append({"id": f"polyhaven:{aid}", "name": a.get("name"), "categories": a.get("categories", [])[:5],
                            "downloads": a.get("download_count", 0), "in_name": _hit(q, name_words)})
    except Exception as e:  # one source down must not stop the other
        print(json.dumps({"warning": f"polyhaven search failed: {e}"}), file=sys.stderr)
    ph = sorted(out, key=lambda x: (not x["in_name"], -x["downloads"]))[:limit]
    acg = []
    try:
        url = ("https://ambientcg.com/api/v3/assets?" +
               urllib.parse.urlencode({"type": KINDS[kind][1], "q": query, "limit": limit, "include": "tags"}))
        for a in get_json(url).get("assets", []):
            acg.append({"id": f"ambientcg:{a.get('id')}", "name": a.get("title") or a.get("id"),
                        "tags": (a.get("tags") or [])[:6]})
    except Exception as e:
        print(json.dumps({"warning": f"ambientcg search failed: {e}"}), file=sys.stderr)
    res = {"kind": kind, "query": query, "polyhaven": ph, "ambientcg": acg}
    if not ph and not acg:
        res["note"] = ("nothing fits: build it in code (a turned object from its profile with a Screw modifier, a box "
                       "with bevels), or try a broader word")
    elif not any(x["in_name"] for x in ph) and not acg:
        res["note"] = "no asset is named for this; the matches are by tag only: look before using one"
    return res


# ---------------------------------------------------------------------------------------------------------------
def get_polyhaven(aid, res):
    info = get_json(f"https://api.polyhaven.com/info/{aid}")
    files = get_json(f"https://api.polyhaven.com/files/{aid}")
    kind = {0: "hdri", 1: "texture", 2: "model"}[info["type"]]
    base = os.path.join(LIB, kind, "polyhaven", aid)
    got = {}
    if kind == "hdri":
        f = files["hdri"].get(res) or files["hdri"][sorted(files["hdri"])[0]]
        f = f.get("hdr") or f.get("exr")
        got["hdri"] = download(f["url"], os.path.join(base, os.path.basename(f["url"])), f.get("md5"))
    elif kind == "texture":
        want = {"Diffuse": "color", "nor_gl": "normal", "Rough": "rough", "Displacement": "disp", "Metal": "metal",
                "AO": "ao"}
        for key, role in want.items():
            if key in files and res in files[key]:
                fmt = files[key][res].get("jpg") or files[key][res].get("png") or next(iter(files[key][res].values()))
                got[role] = download(fmt["url"], os.path.join(base, os.path.basename(fmt["url"])), fmt.get("md5"))
    else:
        g = files["gltf"].get(res) or files["gltf"][sorted(files["gltf"])[0]]
        g = g["gltf"]
        got["gltf"] = download(g["url"], os.path.join(base, os.path.basename(g["url"])), g.get("md5"))
        for rel, inc in (g.get("include") or {}).items():
            download(inc["url"], inside(base, rel), inc.get("md5"))
    return kind, base, got, {
        "source": "Poly Haven", "page": f"https://polyhaven.com/a/{aid}", "licence": "CC0 1.0",
        "authors": list((info.get("authors") or {}).keys()), "name": info.get("name"),
        "dimensions_mm": info.get("dimensions"), "resolution": res}


def get_ambientcg(aid, res):
    url = "https://ambientcg.com/api/v3/assets?" + urllib.parse.urlencode({"id": aid, "include": "downloads"})
    assets = get_json(url).get("assets", [])
    if not assets:
        raise SystemExit(f"ambientCG has no asset {aid}")
    a = assets[0]
    t = a.get("type", "material")
    kind = {"material": "texture", "hdri": "hdri", "3d-model": "model"}.get(t, "texture")
    downs = a.get("downloads", [])
    want = res.upper() + "-JPG" if kind == "texture" else res.upper()
    pick = next((d for d in downs if d.get("attributes", "").upper() == want), None) or \
        next((d for d in downs if d.get("attributes", "").upper().startswith(res.upper())), None) or \
        (downs[0] if downs else None)
    if not pick:
        raise SystemExit(f"no downloads listed for {aid}")
    base = os.path.join(LIB, kind, "ambientcg", aid)
    name = os.path.basename(urllib.parse.urlparse(pick["url"]).query.split("file=")[-1]) or f"{aid}.{pick.get('extension', 'zip')}"
    path = download(pick["url"], os.path.join(base, name))
    got = {"archive": path}
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            for m in z.namelist():
                dest = inside(base, m)
                if not os.path.exists(dest):
                    z.extract(m, base)
        roles = {"_color": "color", "_normalgl": "normal", "_roughness": "rough", "_displacement": "disp",
                 "_metalness": "metal", "_ambientocclusion": "ao"}
        for f in os.listdir(base):
            low = f.lower()
            for k, role in roles.items():
                if k in low and low.endswith((".jpg", ".png", ".exr")):
                    got[role] = os.path.join(base, f)
            if low.endswith((".hdr", ".exr")) and kind == "hdri":
                got["hdri"] = os.path.join(base, f)
            if low.endswith((".glb", ".gltf", ".fbx", ".obj")) and kind == "model":
                got["model"] = os.path.join(base, f)
    return kind, base, got, {"source": "ambientCG", "page": f"https://ambientcg.com/a/{aid}", "licence": "CC0 1.0",
                             "name": a.get("title") or aid, "resolution": pick.get("attributes")}


def get(ident, res):
    src, _, aid = ident.partition(":")
    if src == "polyhaven":
        kind, base, got, meta = get_polyhaven(aid, res.lower())
    elif src == "ambientcg":
        kind, base, got, meta = get_ambientcg(aid, res)
    else:
        raise SystemExit("id must be polyhaven:<id> or ambientcg:<id>")
    meta.update({"id": ident, "kind": kind, "files": got})
    with open(os.path.join(base, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return meta


def listing():
    out = []
    for root, _, files in os.walk(LIB):
        if "manifest.json" in files:
            with open(os.path.join(root, "manifest.json"), encoding="utf-8") as f:
                m = json.load(f)
            out.append({"id": m.get("id"), "kind": m.get("kind"), "name": m.get("name"), "licence": m.get("licence")})
    return {"library": LIB, "assets": out}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("kind", choices=list(KINDS))
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=12)
    g = sub.add_parser("get")
    g.add_argument("id")
    g.add_argument("--res", default="2k", help="1k (previews), 2k (default), 4k (close-ups)")
    sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "search":
        print(json.dumps(search(a.kind, a.query, a.limit), ensure_ascii=False))
    elif a.cmd == "get":
        print(json.dumps(get(a.id, a.res), ensure_ascii=False))
    else:
        print(json.dumps(listing(), ensure_ascii=False))


if __name__ == "__main__":
    main()
