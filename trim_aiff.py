#!/usr/bin/env python3
"""Cut AIFF audio down to the first 5 minutes. Originals are not changed.

  python trim_aiff.py sound.aiff
  python trim_aiff.py project.zip 1-Hour_Loud_Fire_Alarm_Sound_Effect_-_Wheelock.aiff
"""
import io, struct, sys, zipfile
from pathlib import Path

SECONDS = 5 * 60

def trim(data):
    if data[:4] != b"FORM" or data[8:12] not in (b"AIFF", b"AIFC"):
        sys.exit("Not an AIFF file")
    chunks, pos = [], 12
    while pos + 8 <= len(data):
        cid, size = struct.unpack(">4sI", data[pos:pos+8])
        chunks.append([cid, data[pos+8:pos+8+size]])
        pos += 8 + size + size % 2
    comm = next(c for c in chunks if c[0] == b"COMM")
    body = comm[1]
    if data[8:12] == b"AIFC" and body[18:22] not in (b"NONE", b"sowt", b"twos", b"fl32", b"FL32"):
        sys.exit("Compressed audio is not supported")
    channels, frames, bits = struct.unpack(">hIh", body[:8])
    exp, mant = struct.unpack(">HQ", body[8:18])  # sample rate (80-bit float)
    rate = mant * 2.0 ** ((exp & 0x7FFF) - 16383 - 63)
    keep = min(frames, int(rate * SECONDS))
    length = keep * channels * ((bits + 7) // 8)
    comm[1] = body[:2] + struct.pack(">I", keep) + body[6:]
    out = io.BytesIO()
    for cid, c in chunks:
        if cid == b"SSND":
            offset = struct.unpack(">I", c[:4])[0]
            c = c[:8 + offset + length]
        out.write(cid + struct.pack(">I", len(c)) + c + b"\0" * (len(c) % 2))
    print(f"{frames / rate:.0f} s -> {keep / rate:.0f} s")
    return b"FORM" + struct.pack(">I", out.tell() + 4) + data[8:12] + out.getvalue()

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    src = Path(sys.argv[1])
    dst = src.with_name(src.stem + "_5min" + src.suffix)
    if src.suffix.lower() != ".zip":
        dst.write_bytes(trim(src.read_bytes()))
    else:
        if len(sys.argv) != 3: sys.exit(__doc__)
        with zipfile.ZipFile(src) as zin:
            hits = [i for i in zin.infolist() if i.filename.split("/")[-1] == sys.argv[2]
                    and not i.filename.startswith("__MACOSX")]
            if not hits: sys.exit("That audio file is not in the zip")
            with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
                for i in zin.infolist():
                    d = zin.read(i)
                    zout.writestr(i, trim(d) if i in hits else d, zipfile.ZIP_DEFLATED)
    print("Saved", dst)

if __name__ == "__main__":
    main()
