# ES File Explorer mods

Kumpulan mod APK ES File Explorer (semua bisa di-build ulang dari source/patch di repo ini).

| Versi | Folder | Status |
|---|---|---|
| 4.4.3.9 (versionCode 10355) | [`4.4.3.9/`](4.4.3.9/) | Premium + No-Ads + Google Drive/Google sign-in fix |
| 4.5.4.1 (versionCode 10595) | [`4.5.4.1/`](4.5.4.1/) | Premium + No-Ads (normal + coexist) |

## Struktur tiap folder

```
<versi>/
  README.md              ringkasan patch & cara build
  es*.apk                APK asli (base apkmirror) untuk dex-swap
  mod.jks                keystore (alias: mod, storepass: android)
  scripts/
    apply_mods.py        semua edit smali (patch sebenarnya ada di sini)
    fix_res_dollar.py    perbaikan nama resource '$' yang ditolak aapt2
    build.sh             decode -> patch -> apktool b -> dex-swap -> align -> sign
    coexist.py           (4.5.4.1) rename package+authority untuk build berdampingan
  ES_File_Explorer_*.apk hasil build yang sudah ditandatangani
```

## Build ulang

Butuh Termux dengan `openjdk-21 apktool aapt2 apksigner zipalign zip`:

```bash
cd 4.4.3.9 && bash scripts/build.sh     # -> ES_File_Explorer_4.4.3.9_Premium_NoAds.apk
cd 4.5.4.1 && bash scripts/build.sh     # -> ..._Premium_NoAds.apk + ..._Coexist.apk
```

Semua patch ada di script Python (tanpa perlu edit manual) — `apply_mods.py` membaca hasil
`apktool d` lalu mengganti method/string smali yang relevan.

## Ringkasan teknis

- **Premium**: getter `isVip` / flag pref premium dipaksa `true`.
- **Iklan**: method daftar channel iklan (`uz.a/b` di 4.4.3.9, `c40.a/b` di 4.5.4.1) mengembalikan
  `ArrayList` kosong → semua jalur iklan mediated jawab "no priority" tanpa request SDK.
- **Google Drive (4.4.3.9)**: login dipaksa lewat WebView OAuth `CreateOAuthNetDisk`
  (bukan Google Sign-In Play Services yang gagal `DEVELOPER_ERROR` setelah re-sign),
  lalu client OAuth ES yang dinonaktifkan Google (`401 disabled_client`) diganti ke
  client publik GNOME Online Accounts + `redirect_uri=http://localhost/oauth2callback`
  dan scope `drive.metadata` dihapus.
- **Coexist (4.5.4.1)**: package jadi `com.estrongs.android.p0p`, provider authority jadi
  `com.estrongs.fmod1` supaya bisa terpasang berdampingan dengan ES asli.

Keystore `mod.jks` disertakan agar tanda tangan build sama (update APK tanpa uninstall).
