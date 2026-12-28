#!/usr/bin/env bash
# Rebuild the modded ES File Explorer 4.5.4.1 APKs (normal + coexist) on Termux.
#
# Inputs in this folder:
#   es.apk     - original 4.5.4.1 APK (apkmirror base)
#   mod.jks    - signing keystore (alias: mod, storepass: android)
#
# Requires Termux packages: openjdk-21 apktool aapt2 apksigner zipalign zip
set -euo pipefail
cd "$(dirname "$0")/.."

ORIG=es.apk
KEYSTORE=mod.jks
KS_PASS=android
KS_ALIAS=mod
WORK=src
OUT=ES_File_Explorer_4.5.4.1_Premium_NoAds.apk
OUT_COEXIST=ES_File_Explorer_4.5.4.1_Premium_NoAds_Coexist.apk

[ -f "$ORIG" ] || { echo "missing $ORIG"; exit 1; }
[ -f "$KEYSTORE" ] || { echo "missing $KEYSTORE"; exit 1; }

rm -rf "$WORK"
apktool d -f -q "$ORIG" -o "$WORK"
python3 scripts/apply_mods.py "$WORK"
python3 scripts/fix_res_dollar.py "$WORK"
apktool b "$WORK" -o mod_unsigned.apk

# dex-swap only the changed dex (classes4.dex) into the original APK
python3 - <<'PY'
import zipfile
orig, mod, out = "es.apk", "mod_unsigned.apk", "mod_swap.apk"
changed = {"classes4.dex"}
with zipfile.ZipFile(orig) as zo, zipfile.ZipFile(mod) as zm, zipfile.ZipFile(out, "w") as zw:
    for info in zo.infolist():
        data = zm.read(info.filename) if info.filename in changed else zo.read(info.filename)
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zw.writestr(zi, data)
print("dex swap done ->", out)
PY

zipalign -f -p 4 mod_swap.apk mod_swap_aligned.apk
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$KS_PASS" --ks-key-alias "$KS_ALIAS" \
    --out "$OUT" mod_swap_aligned.apk

# coexist variant: rename package + provider authority, then re-sign
python3 scripts/coexist.py "$OUT" coexist.apk
zipalign -f -p 4 coexist.apk coexist_aligned.apk
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$KS_PASS" --ks-key-alias "$KS_ALIAS" \
    --out "$OUT_COEXIST" coexist_aligned.apk

apksigner verify "$OUT" "$OUT_COEXIST"
zipalign -c 4 "$OUT"
zipalign -c 4 "$OUT_COEXIST"
echo "built $OUT and $OUT_COEXIST"
