#!/usr/bin/env python3
"""Make the modded APK coexist with an already installed ES File Explorer.

Usage: python3 coexist.py <in.apk> <out.apk>

Renames (equal-length byte replacements, all entries incl. resources.arsc and
the UTF-16LE manifest string pool, dex checksums fixed afterwards):
  package   com.estrongs.android.pop -> com.estrongs.android.p0p
  authority com.estrongs.files      -> com.estrongs.fmod1
The result must be re-aligned and re-signed (build.sh does that).
"""
import hashlib
import struct
import sys
import zipfile
import zlib

RENAMES = [
    (b"com.estrongs.android.pop", b"com.estrongs.android.p0p"),
    (b"com.estrongs.files", b"com.estrongs.fmod1"),
]


def fix_dex(data: bytes) -> bytes:
    b = bytearray(data)
    if b[:4] != b"dex\n":
        return data
    b[12:32] = hashlib.sha1(bytes(b[32:])).digest()
    struct.pack_into("<I", b, 8, zlib.adler32(bytes(b[12:])) & 0xFFFFFFFF)
    return bytes(b)


def main(src, dst):
    zin = zipfile.ZipFile(src)
    with zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            changed = False
            for old, new in RENAMES:
                assert len(old) == len(new)
                old16 = old.decode().encode("utf-16-le")
                new16 = new.decode().encode("utf-16-le")
                if data.count(old) or data.count(old16):
                    data = data.replace(old, new).replace(old16, new16)
                    changed = True
            if changed and info.filename.endswith(".dex"):
                data = fix_dex(data)
            zi = zipfile.ZipInfo(info.filename, info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.create_system = info.create_system
            zi.flag_bits = info.flag_bits & ~0x08
            zout.writestr(zi, data)
            if changed:
                print("renamed in", info.filename)
    print("written", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
