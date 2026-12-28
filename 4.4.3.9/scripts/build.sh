#!/usr/bin/env bash
# Rebuild the modded ES File Explorer 4.4.3.9 APK on Termux.
#
# Inputs (put in this folder or edit paths below):
#   es4439.apk          - original apkmirror APK (base for dex-swap)
#   mod.jks             - signing keystore (alias: mod, storepass: android)
#
# Requires Termux packages: openjdk-21 apktool aapt2 apksigner zipalign zip
set -euo pipefail
cd "$(dirname "$0")/.."

ORIG=es4439.apk
KEYSTORE=mod.jks
KS_PASS=android
KS_ALIAS=mod
WORK=src4439
OUT=ES_File_Explorer_4.4.3.9_Premium_NoAds.apk

[ -f "$ORIG" ] || { echo "missing $ORIG"; exit 1; }
[ -f "$KEYSTORE" ] || { echo "missing $KEYSTORE"; exit 1; }

# 1) decode
rm -rf "$WORK"
apktool d -f -q "$ORIG" -o "$WORK"

# 2) apply smali mods
python3 scripts/apply_mods.py "$WORK"

# 3) fix aapt2-invalid resource names that start with '$'
python3 scripts/fix_res_dollar.py "$WORK"

# 4) build
apktool b "$WORK" -o mod_unsigned.apk

# 5) dex-swap: replace only the changed dex files in the original APK
python3 - <<'PY'
import zipfile
orig, mod, out = "es4439.apk", "mod_unsigned.apk", "mod_swap.apk"
changed = {"classes.dex", "classes5.dex"}
with zipfile.ZipFile(orig) as zo, zipfile.ZipFile(mod) as zm, zipfile.ZipFile(out, "w") as zw:
    for info in zo.infolist():
        data = zm.read(info.filename) if info.filename in changed else zo.read(info.filename)
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zw.writestr(zi, data)
print("dex swap done ->", out)
PY

# 6) align + sign
zipalign -f -p 4 mod_swap.apk mod_swap_aligned.apk
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$KS_PASS" --ks-key-alias "$KS_ALIAS" \
    --out "$OUT" mod_swap_aligned.apk
apksigner verify "$OUT"
zipalign -c 4 "$OUT"
echo "built $OUT"
