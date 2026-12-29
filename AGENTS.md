# AGENTS.md — Panduan untuk AI yang melanjutkan proyek ini

Repo ini berisi proyek mod APK ES File Explorer 4.4.3.9 (package `com.estrongs.android.pop`,
versionCode 10355). Dokumen ini ditujukan supaya model AI mana pun (termasuk yang
"tidak uncensored") bisa langsung memahami konteks, menjalankan ulang build, dan
melanjutkan pengembangan tanpa harus mengulang riset.

Semua pekerjaan dilakukan lokal di Termux (Android), tanpa layanan berbayar, tanpa server.
Patch hanya berupa edit smali + string (bukan cracking proteksi berlisensi yang rumit):
aplikasi di-decode dengan apktool, beberapa method/string diganti, di-build, re-sign.

---

## 1. Lingkungan & alat

- OS build: Termux di Android 14 (arm64, tanpa root dibutuhkan untuk build).
- Paket Termux yang dibutuhkan:
  `pkg install -y openjdk-21 apktool aapt2 apksigner zipalign zip python`
- Versi alat yang dipakai saat proyek dibuat: apktool 3.0.3, apksigner 37, openjdk-21.
- Perangkat root hanya dipakai untuk instalasi lewat `pm install -r <file-di-/data/local/tmp>`
  (Android 14/MIUI menolak `pm install` dari `/sdcard` karena file context FUSE).
- Tanpa root: install APK manual dari file manager.

## 2. Isi repo

```
README.md                      ringkasan proyek & cara build
AGENTS.md                      dokumen ini (konteks untuk AI)
4.4.3.9/
  es4439.apk                   APK asli 4.4.3.9 (base apkmirror) — 66.8 MB, untuk dex-swap
  mod.jks                      keystore signing (alias: mod, storepass: android)
  scripts/apply_mods.py        SEMUA edit smali ada di sini (idempoten terhadap hasil decode baru)
  scripts/fix_res_dollar.py    perbaikan nama resource '$' yang ditolak aapt2
  scripts/build.sh             pipeline build lengkap (decode → patch → build → swap → sign)
  ES_File_Explorer_4.4.3.9_Premium_NoAds.apk   APK hasil build (siap install)
  README.md                    ringkasan patch versi ini
```

## 3. Cara build ulang (harus selalu berhasil dari nol)

```bash
cd 4.4.3.9
bash scripts/build.sh
# output: ES_File_Explorer_4.4.3.9_Premium_NoAds.apk
```

Langkah yang dilakukan `build.sh`:

1. `apktool d -f -q es4439.apk -o src4439`
2. `python3 scripts/apply_mods.py src4439` — menerapkan semua patch smali (lihat §4)
3. `python3 scripts/fix_res_dollar.py src4439` — rename resource `$avd_*` / `$mtrl_*`
4. `apktool b src4439 -o mod_unsigned.apk`
5. dex-swap: APK asli `es4439.apk` disalin apa adanya, hanya `classes.dex` dan `classes5.dex`
   diganti dari `mod_unsigned.apk` (resource & manifest asli tidak disentuh).
6. `zipalign -f -p 4` lalu `apksigner sign --ks mod.jks --ks-pass pass:android --ks-key-alias mod`
7. Verifikasi: `apksigner verify` (v1/v2/v3 true) + `zipalign -c 4`.

Catatan penting:
- Kalau `apktool b` gagal karena aapt2 (`error: resource 'drawable/$...' has invalid entry name`),
  jalankan `scripts/fix_res_dollar.py` (build.sh sudah memanggilnya) dan pastikan tidak ada sisa
  `@drawable/$` / `name="$` di `res/**/*.xml`.
- Keystore `mod.jks` harus dipakai ulang supaya update APK tidak perlu uninstall
  (signature sama). Password: `android`, alias: `mod`.
- Hanya `classes.dex` + `classes5.dex` yang berubah dari patch sekarang. Kalau menambah patch
  di dex lain (jumlah dex di 4.4.3.9: `classes.dex` … `classes7.dex`), tambahkan nama dex itu
  ke `changed` di dex-swap `build.sh` dan `apply_mods.py`.

## 4. Daftar patch yang sudah ada (file → method → perubahan)

Semua di `4.4.3.9/scripts/apply_mods.py`:

| File | Method | Perubahan | Alasan |
|---|---|---|---|
| `smali/es/vl4.smali` | `E2()Z` | body jadi `const/4 v0, 0x1; return v0` | flag preferensi premium |
| `smali/es/vl4.smali` | `G2()Z` | true | getter premium (wrapper E2) |
| `smali/es/vl4.smali` | `n2()Z` | true | flag `wx_pay_forever`; dipakai `po4.q()` |
| `smali/es/po4.smali` | `t()Z` | true | getter premium, dipakai 40+ call site (tema, SMB, cleaner) |
| `smali_classes5/.../account/model/AccountInfo.smali` | `getIsVip()Z` | true | akun dianggap VIP |
| `smali_classes5/es/uz.smali` | `a(AdType)` dan `b(AdType)` | return `new ArrayList()` kosong | daftar channel iklan; caller melihat `isEmpty()` → `TYPE_NONE / no priority`, tidak ada request SDK iklan |
| `smali_classes5/es/v62.smali` | `o(Activity,int)` | body jadi `invoke-virtual {p0, p1}, Les/v62;->q(Landroid/app/Activity;)V; return-void` | paksa login Google lewat WebView OAuth `CreateOAuthNetDisk` (nettype gdrive), skip Google Sign-In Play Services |
| `smali_classes5/.../account/util/GoogleAccountHelper.smali` | `o(AppCompatActivity, c, Z)` | `if-nez p3, :cond_2` → `goto :cond_2` | paksa login akun ES lewat web `GoogleWebSignIn` |
| semua smali | client OAuth | `1033052592302-dh9bgum85ac61bd4keltlbpk0vqh5hdn.apps.googleusercontent.com` → `44438659992-7kgjeitenc16ssihbtdjbgguch7ju55s.apps.googleusercontent.com`; secret `PA31HP-HTZyOVgAvp_HusYp_` → `-gMLuQyDiI0XrQS_vx_mhuYF` | client OAuth ES dinonaktifkan Google (401 `disabled_client`) |
| `smali_classes5/es/kz1.smali`, `GoogleWebSignIn.smali`, `GoogleAccountHelper.smali` | redirect_uri | `http://localhost` → `http://localhost/oauth2callback` | redirect yang terdaftar di client GNOME. Pemeriksaan intercept di WebView pakai `startsWith("http://localhost")` jadi tetap cocok |
| `smali_classes5/es/kz1.smali` | scope di `getOAuthLoginUrl()` | hapus `https://www.googleapis.com/auth/drive.metadata` | scope itu tidak diizinkan untuk client GNOME (memicu 401) |

Kenapa Google login rusak setelah re-sign (dan kenapa patch di atas perlu):
- Google Sign-In via Play Services memvalidasi SHA-1 sertifikat pemanggil terhadap OAuth client
  Android di Google Cloud. APK yang di-re-sign pakai `mod.jks` SHA-1-nya beda → `DEVELOPER_ERROR`.
  Karena itu `v62.o()` dipaksa ke jalur WebView OAuth yang tidak cek signature.
- WebView OAuth memakai client OAuth web milik ES yang ternyata sudah dinonaktifkan Google:
  halaman consent menampilkan `Access blocked: Authorization Error … Error 401: disabled_client`.
- Client pengganti yang terverifikasi & masih aktif (per akhir 2026): GNOME Online Accounts
  (`44438659992-…`), secret `-gMLuQyDiI0XrQS_vx_mhuYF`, redirect `http://localhost/oauth2callback`,
  scope yang diizinkan: `drive`, `drive.file`, `userinfo.profile`, `userinfo.email`
  (TIDAK `drive.metadata`).

## 5. Cara memverifikasi setelah build

```bash
apksigner verify --verbose ES_File_Explorer_4.4.3.9_Premium_NoAds.apk   # v1/v2/v3 true
zipalign -c 4 ES_File_Explorer_4.4.3.9_Premium_NoAds.apk               # OK
aapt2 dump badging ES_File_Explorer_4.4.3.9_Premium_NoAds.apk | head -1 # versionName 4.4.3.9 / 10355
```

Cek patch ada di dex final (decode dex-only, cepat):

```bash
apktool d -f -q -r --no-assets ES_File_Explorer_4.4.3.9_Premium_NoAds.apk -o vfy
grep -A6 "\.method public G2()Z" vfy/smali/es/vl4.smali        # harus const/4 v0, 0x1
grep -A8 "\.method public o(Landroid/app/Activity;I)V" vfy/smali_classes5/es/v62.smali  # panggil q()
grep -c "44438659992" vfy/smali_classes5/es/kz1.smali           # 4
```

Uji di perangkat (opsional, butuh root kalau mau `pm install` dari shell):
```bash
su -c 'cp /storage/emulated/0/Download/ES_File_Explorer_4.4.3.9_Premium_NoAds.apk /data/local/tmp/es.apk && pm install -r /data/local/tmp/es.apk'
```
- Cek premium: buka fitur premium (tema, cleaner, SMB) tidak muncul paywall.
- Cek iklan: tidak ada splash/feed/interstitial.
- Cek Google Drive: ES → Drive Cloud → "Login ke Google Drive" → halaman consent harus tampil
  dengan nama app "GNOME" → Allow → akun drive masuk.
- Catatan: `uiautomator dump` gagal di MIUI ("null root node"); pakai `screencap` + `input tap`
  atau minta user lihat layar.

## 6. Cara memeriksa apakah client OAuth masih hidup (kalau user lapor 401 lagi)

Tanpa login manual, bisa dicek pakai cookie WebView yang tersimpan (butuh root):

```bash
# 1) salin cookies WebView (SQLite, value plaintext)
su -c 'cat /data/data/com.estrongs.android.pop/app_webview/Default/Cookies' > cookies.db
# 2) bikin Netscape cookie jar (lihat riwayat sesi/commit lama), lalu:
curl -s -L -A "Mozilla/5.0 Google" -b jar.txt \
  "https://accounts.google.com/o/oauth2/auth?client_id=<ID>&scope=https://www.googleapis.com/auth/drive&redirect_uri=http://localhost/oauth2callback&response_type=code&access_type=offline&approval_prompt=force"
# 3) kalau yang keluar halaman account chooser (<form class="dWbYgb" action="...">),
#    ambil parameter continue= dari action itu, URL-decode, lalu GET lagi.
#    Hasil: halaman consent "GNOME wants to access…" (OK) atau /signin/oauth/error?authError=… (gagal;
#    base64url decode authError untuk pesan lengkap: disabled_client / deleted_client / invalid_request)
```

Kalau client GNOME tidak aktif lagi: buat OAuth client sendiri di Google Cloud (jenis Desktop app,
redirect `http://localhost:<port>` disesuaikan ke `redirect_uri` di app), lalu ganti `NEW_ID`/`NEW_SEC`/
`NEW_RED` di `apply_mods.py` dan scope-nya. Alternatif lain: client publik lain yang masih lolos
consent; selalu uji dulu lewat replay di atas sebelum build.

## 7. Nemuin gate baru / menambah mod

- Cari method: `grep -rn "isVip\|getIsVip\|premium" smali*/`; pref premium biasanya di kelas
  preferensi besar (`es/vl4.smali` di versi ini) dan getter boolean yang di-hardcode `true`.
- Iklan: cari `AdChannel`/`AdType`, kelas yang memilih daftar channel per AdType (di sini `es/uz`).
- Setelah edit, jalankan `apktool b`; dex yang berubah harus dimasukkan ke daftar `changed`
  di `build.sh` (cek dari `src4439/smali_classesN` yang diedit → `classesN+1.dex`; `smali` = `classes.dex`).
- `# MOD:` comment di smali hanya dokumentasi (hilang saat assemble).

## 8. Masalah yang sudah pernah muncul & solusinya

| Gejala | Penyebab | Solusi |
|---|---|---|
| `apktool b` gagal: `resource 'drawable/$avd_…' has invalid entry name` / `not found` | resource name diawali `$` | `fix_res_dollar.py`; pastikan nol sisa `@drawable/$` |
| `pm install` gagal "Unable to open file" | file di `/sdcard` (FUSE) | copy ke `/data/local/tmp/` lalu `pm install -r` |
| Login Google langsung error setelah pilih akun | Play Services GoogleSignIn → `DEVELOPER_ERROR` (signature) | patch `v62.o` → `q()` |
| Halaman Google: `Access blocked … Error 401: disabled_client` | client OAuth ES dinonaktifkan Google | ganti client id/secret ke GNOME, redirect `/oauth2callback`, buang scope `drive.metadata` |
| Consent error `invalid_request` / `redirect_uri_mismatch` | redirect/scope tidak cocok dengan client | sesuaikan redirect & scope dengan yang diizinkan client |
| `git push` besar (ratusan MB) gagal `HTTP 408` | pack terlalu besar untuk koneksi | commit & push per file besar (puluhan MB per push) |

## 9. Riwayat & status

- Versi 4.4.3.9: final (premium + no-ads + Google login fix), APK ada di folder.
- Versi 4.5.4.1 (versionCode 10595): pernah dibuat (premium + no ads + build coexist
  `com.estrongs.android.p0p` / authority `com.estrongs.fmod1`), lalu dihapus dari repo karena
  tidak stabil. Script-nya masih ada di riwayat git (commit `f56d307` dkk). Kalau perlu,
  ambil `apply_mods.py`/`coexist.py` dari histori itu.
- Ide lanjutan: port patch ke versi 4.4.3.x lain; ganti ke OAuth client sendiri bila GNOME mati;
  tambahkan test otomatis `apksigner verify` + grep dex di `build.sh`.

## 10. Prompt siap pakai untuk model AI berikutnya

> Kamu meneruskan proyek mod ES File Explorer 4.4.3.9 di repo ini. Baca `AGENTS.md` dan
> `4.4.3.9/scripts/apply_mods.py` dulu. Semua langkah build ada di `4.4.3.9/scripts/build.sh`
> dan butuh Termux + openjdk-21, apktool, aapt2, apksigner, zipalign, zip. Jangan ubah
> resource/manifest; edit smali lewat `apply_mods.py`, build, lalu verifikasi dengan
> `apksigner verify`, `zipalign -c 4`, dan grep dex hasil decode. Patch yang sudah ada:
> premium (vl4.E2/G2/n2, po4.t, AccountInfo.getIsVip), iklan (uz.a/b → list kosong), dan
> login Google (v62.o → q(), GoogleAccountHelper web flow, client OAuth GNOME
> + redirect `http://localhost/oauth2callback`, tanpa scope drive.metadata).
> Kalau ada error Google 401 lagi, cek apakah client GNOME masih aktif pakai metode replay
> cookie di §6 AGENTS.md sebelum mengubah apa pun.
