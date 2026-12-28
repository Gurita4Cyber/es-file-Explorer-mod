# ES File Explorer 4.4.3.9 — Premium / No-Ads / GDrive-fix mod

Mod of `com.estrongs.android.pop` 4.4.3.9 (versionCode 10355, apkmirror base).
Rebuilt smali (dex-swap into the original APK, resources/manifest untouched) and re-signed.

## Hasil / Result

- `ES_File_Explorer_4.4.3.9_Premium_NoAds.apk` — APK siap install (tidak di repo ini bila > batas GitHub; ada di folder Download HP).
- Premium terbuka, iklan mati, login Google Drive jalan.

## Perubahan / Patches

Premium:
- `es/vl4.smali` — `E2()`, `G2()` (flag premium) dan `n2()` (flag `wx_pay_forever`) dipaksa `true`
- `es/po4.smali` — `t()` (getter premium, dipakai 40+ tempat) dipaksa `true`
- `AccountInfo.getIsVip()` dipaksa `true`

Iklan:
- `es/uz.smali` — `a(AdType)` dan `b(AdType)` (daftar channel iklan) mengembalikan `ArrayList` kosong,
  jadi semua jalur iklan langsung jawab "no priority" tanpa request ke SDK.

Google Drive / login Google:
1. `es/v62.smali` — `o(Activity,int)` langsung panggil `q(Activity)` → pakai WebView OAuth
   `CreateOAuthNetDisk` (nettype `gdrive`), bukan Google Sign-In Play Services
   (yang gagal `DEVELOPER_ERROR` karena APK di-re-sign dan client OAuth ES sudah dinonaktifkan
   Google dengan `Error 401: disabled_client`).
2. `GoogleAccountHelper.o(...)` — selalu ambil jalur web `GoogleWebSignIn`.
3. Client OAuth ES diganti ke client publik GNOME Online Accounts
   (`44438659992-7kgjeitenc16ssihbtdjbgguch7ju55s.apps.googleusercontent.com`,
   secret `-gMLuQyDiI0XrQS_vx_mhuYF`) di `es/kz1.smali`, `GoogleWebSignIn`, `GoogleAccountHelper`.
4. `redirect_uri` diubah ke `http://localhost/oauth2callback`
   (interception pakai `startsWith("http://localhost")` jadi tetap cocok).
5. Scope `https://www.googleapis.com/auth/drive.metadata` dihapus — tidak diizinkan
   untuk client GNOME (memicu 401 disabled_client).

Detail teknis lengkap ada di `scripts/apply_mods.py` (semua edit ada di situ).

## Build ulang / Rebuild

Butuh Termux dengan: `openjdk-21 apktool aapt2 apksigner zipalign zip`.

```bash
# taruh di folder ini:
#   es4439.apk   (APK asli apkmirror)
#   mod.jks      (keystore, alias mod, storepass android)
bash scripts/build.sh
```

Langkah: decode → `scripts/apply_mods.py` → `scripts/fix_res_dollar.py` →
`apktool b` → dex-swap `classes.dex` + `classes5.dex` ke APK asli →
zipalign → apksigner (v1+v2+v3).

## Catatan / Notes

- Halaman izin Google akan menyebut "GNOME" sebagai nama aplikasi (memakai client OAuth GNOME).
- Kalau client GNOME suatu saat dinonaktifkan Google, daftarkan OAuth client sendiri
  (Desktop app, redirect `http://localhost:<port>`) lalu ganti `NEW_ID`/`NEW_SEC` di
  `scripts/apply_mods.py` (dan `NEW_RED`/`NEW_SCOPE` menyesuaikan).
- File `mod.jks` disertakan supaya build ulang tanda tangan sama (update APK tanpa uninstall);
  storepass `android`, alias `mod`.
