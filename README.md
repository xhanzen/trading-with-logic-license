# Trading with Logic — Pusat Lisensi GitHub

**Pemilik:** `xhanzen`  
**Produk:** `TWL_PRO`  
**Repository:** `xhanzen/trading-with-logic-license`

Repository publik ini menyimpan daftar lisensi untuk EA Trading with Logic MT5. Sistem ini menggunakan **Login ID MT5 saja** untuk mengikat lisensi. Nama server broker tidak diperlukan.

Repository ini **tidak menyimpan** source code EA, nama client, License Key asli, Login ID MT5 dalam bentuk teks, atau token akses.

## Tautan data lisensi

- Daftar lisensi: https://raw.githubusercontent.com/xhanzen/trading-with-logic-license/main/licenses.json
- Informasi versi EA: https://raw.githubusercontent.com/xhanzen/trading-with-logic-license/main/versions.json

## Isi file

- `licenses.json`: daftar hash aktivasi, status lisensi, dan tanggal kedaluwarsa UTC.
- `versions.json`: informasi versi rilis EA.
- `license_admin.py`: alat admin lokal untuk membuat, memperpanjang, dan mencabut lisensi.

## Persiapan alat admin

Komputer admin memerlukan Python 3.10 atau yang lebih baru. File `license_admin.py` dan `licenses.json` harus berada di folder yang sama.

## Membuat lisensi baru

Buka CMD/Terminal di folder repository, lalu jalankan perintah berikut (contoh masa aktif 30 hari):

```bash
python license_admin.py add --login 12345678 --days 30
```

Ganti:
- `12345678` dengan Login ID akun MT5 milik client.
- `30` dengan jumlah hari masa aktif lisensi.

**Nama server broker tidak perlu dimasukkan.** Alat admin akan membuat License Key acak dan menampilkannya **satu kali**. Salin dan simpan key tersebut dengan aman, lalu kirim secara pribadi ke client. License Key asli tidak disimpan di repository publik.

Setelah perintah selesai, file `licenses.json` akan berubah. Upload/commit file yang sudah diperbarui ke branch `main` di GitHub agar EA dapat membaca data lisensi terbaru.

## Memperpanjang lisensi

Gunakan License Key dan Login ID MT5 yang sama:

```bash
python license_admin.py extend --key "TWL-..." --login 12345678 --days 30
```

Perintah ini menambahkan 30 hari dari tanggal kedaluwarsa saat ini. Jika lisensi sudah kedaluwarsa, perpanjangan dihitung mulai waktu sekarang.

Setelah itu, upload/commit file `licenses.json` yang sudah berubah ke GitHub.

## Mencabut lisensi

```bash
python license_admin.py revoke --key "TWL-..." --login 12345678
```

Status lisensi akan berubah menjadi `revoked`. Upload/commit file `licenses.json` yang sudah berubah ke GitHub.

## Cara memperbarui data di GitHub

1. Buka repository ini di GitHub.
2. Buka file `licenses.json`.
3. Pilih ikon pensil (**Edit**) atau unggah file hasil perubahan.
4. Pastikan isi file JSON tetap valid.
5. Klik **Commit changes** untuk menyimpan perubahan ke branch `main`.

Jangan unggah screenshot yang menampilkan License Key atau catatan pribadi client.

## Catatan penting tentang Login ID saja

Lisensi hanya terikat pada nomor Login ID MT5. Jika dua broker berbeda kebetulan memiliki nomor Login ID yang sama, License Key yang sama bisa diterima di kedua akun tersebut. Ini adalah konsekuensi dari pilihan aktivasi tanpa nama server.

## Keamanan dan batasan

1. Sistem GitHub-only ini merupakan pemeriksaan lisensi sederhana, bukan perlindungan anti-modifikasi yang sempurna. Pengguna yang memiliki kemampuan membongkar binary mungkin dapat memodifikasi EA.
2. Jangan pernah memasukkan GitHub Personal Access Token, password, atau rahasia lain ke dalam EA atau repository publik ini.
3. Siapa pun dapat membaca repository publik ini. Data yang disimpan hanya hash aktivasi berentropi tinggi, status, dan masa berlaku—bukan License Key asli atau nomor akun.
4. Konten GitHub Raw dapat tersimpan di cache, sehingga pencabutan lisensi mungkin tidak langsung berlaku di semua tempat.
5. Saat lisensi tidak bisa divalidasi, EA seharusnya menolak **entry baru**, tetapi tetap mengelola posisi yang sudah terbuka dengan aman (SL, TP, BE, dan SL+).
6. Pastikan integrasi EA memakai rumus hash yang sama, berhasil dikompilasi di MetaEditor, dan sudah diuji pada akun demo.

## Rumus aktivasi

Hash aktivasi dihitung dari gabungan teks berikut:

`HURUF_BESAR_LICENSE_KEY|LOGIN_ID_MT5`

Hash dibuat menggunakan SHA-256 dalam format heksadesimal huruf kecil.

## Struktur data registry

Nama field di bawah harus tetap persis seperti ini karena digunakan oleh program:

- `activation_hash`: hash SHA-256 dalam format hex huruf kecil.
- `status`: `active` atau `revoked`.
- `expires_utc`: tanggal/waktu UTC format ISO-8601 yang diakhiri huruf `Z`.

**Jangan mengganti nama field JSON, nilai status, nama file, maupun opsi perintah.** Istilah tersebut merupakan bagian dari format teknis yang dibaca oleh alat admin dan EA.
