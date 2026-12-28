# ES File Explorer 4.5.4.1 — Premium / No-Ads mod (normal + coexist)

Mod of `com.estrongs.android.pop` 4.5.4.1 (versionCode 10595).
Dex-swap into the original APK (resources/manifest untouched), re-signed with `mod.jks`.

## Patches (`scripts/apply_mods.py`)

- `AccountInfo.getIsVip()` → `true` (account always VIP)
- `es/c40.b(AdType)` dan `es/c40.a(AdType)` → `ArrayList` kosong
  (semua jalur iklan mediated langsung "no priority")

## Build

```bash
# butuh di folder ini: es.apk (APK asli 4.5.4.1) + mod.jks
bash scripts/build.sh
```

Output:
- `ES_File_Explorer_4.5.4.1_Premium_NoAds.apk` — package `com.estrongs.android.pop`
  (perlu uninstall ES yang terpasang bila beda signature)
- `ES_File_Explorer_4.5.4.1_Premium_NoAds_Coexist.apk` — package `com.estrongs.android.p0p`,
  authority `com.estrongs.fmod1` (`scripts/coexist.py`) — bisa terpasang berdampingan
  dengan ES File Explorer asli/beda signature.

## Catatan

- File APK hasil mod juga ada di folder ini (`ES_File_Explorer_4.5.4.1_Premium_NoAds*.apk`).
- Login Google akun/drive di versi 4.5.4.1 masih memakai OAuth client ES yang lama;
  lihat project `4.4.3.9` untuk patch client OAuth (GNOME) yang membuat login Google jalan
  setelah Google menonaktifkan client ES (`401 disabled_client`).
