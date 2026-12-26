#!/usr/bin/env python3
"""Make zipped GarageBand projects Windows/NAS safe.

Usage: python band_sanitize.py Song.zip [More.zip ...]
Writes Song_safe.zip next to each input. Originals are never changed.

Bad characters are swapped one-for-one, so names keep the same length and
references stored inside the project files can be patched in place.
"""
import sys, zipfile, unicodedata, re, base64
from pathlib import Path

BAD = set('\\:*?"<>|')
RESERVED = {"CON","PRN","AUX","NUL",*(f"{p}{i}" for p in ("COM","LPT") for i in range(1,10))}

def clean(name):
    out = "".join("-" if c in BAD or ord(c) < 32 else c for c in name)
    body = out.rstrip(". ")
    out = body + "_" * (len(out) - len(body))
    if out.split(".")[0].upper() in RESERVED:
        out = "_" + out[1:]
    return out

def real_name(info):
    n = info.orig_filename
    if not info.flag_bits & 0x800:  # UTF-8 flag not set
        try: n = n.encode("cp437").decode("utf-8")
        except UnicodeError: pass
    return n

def unique(new, taken):
    stem, dot, ext = new.rpartition(".")
    if not dot: stem, ext = new, ""
    for d in "23456789":
        if new.lower() not in taken: return new
        new = stem[:-1] + d + dot + ext
    if new.lower() in taken: sys.exit(f"Too many similar names: {new}")
    return new

def patch(data, patches):
    for a, b in patches:
        data = data.replace(a, b)
    def block(m):  # XML plists hide binary data as base64
        raw = base64.b64decode(m.group(2))
        new = patch(raw, patches)
        if new == raw: return m.group(0)
        text = iter(base64.b64encode(new).decode())
        body = "".join(c if c.isspace() else next(text) for c in m.group(2).decode())
        return m.group(1) + body.encode() + m.group(3)
    if data.startswith(b"<?xml"):
        data = re.sub(rb"(<data>)(.*?)(</data>)", block, data, flags=re.S)
    return data

def process(src):
    dst = src.with_name(src.stem + "_safe.zip")
    with zipfile.ZipFile(src) as zin:
        items = [(i, real_name(i)) for i in zin.infolist()]
        mapping, taken = {}, {}
        for _, path in items:
            parent = ""
            for part in path.split("/"):
                key = parent + "/" + part
                if part and key not in mapping:
                    used = taken.setdefault(parent, set())
                    safe = clean(part)
                    if safe != part: safe = unique(safe, used)
                    used.add(safe.lower())
                    mapping[key] = safe
                parent = key

        renames = {k.rsplit("/",1)[1]: v for k, v in mapping.items() if k.rsplit("/",1)[1] != v}
        patches = []
        for old, new in sorted(renames.items(), key=lambda x: -len(x[0])):
            if len(old) < 4:
                print(f"  Warning: '{old}' is too short to patch safely inside files")
                continue
            pairs = [(old, new)]
            if "." in old[1:]:  # projects also store the name without its extension
                pairs.append((old.rsplit(".", 1)[0], new.rsplit(".", 1)[0]))
            for old_, new_, form in [(a, b, f) for a, b in pairs for f in ("NFC", "NFD")]:
                o, n = unicodedata.normalize(form, old_), unicodedata.normalize(form, new_)
                for enc in ("utf-8", "utf-16-le", "utf-16-be"):
                    a, b = o.encode(enc), n.encode(enc)
                    if len(a) == len(b): patches.append((a, b))

        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
            for info, path in items:
                if path.startswith("__MACOSX/"): continue
                parent, parts = "", []
                for part in path.split("/"):
                    key = parent + "/" + part
                    parts.append(mapping.get(key, part))
                    parent = key
                data = zin.read(info)
                if not path.lower().endswith((".aif",".aiff",".caf",".wav",".m4a",".mp3",".jpg",".png")):
                    data = patch(data, patches)
                out = zipfile.ZipInfo("/".join(parts), info.date_time)
                out.external_attr = info.external_attr
                out.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(out, data)
    for old, new in renames.items():
        print(f"  {old}  ->  {new}")
    print(f"Saved {dst}")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    for f in sys.argv[1:]:
        process(Path(f))
