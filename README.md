# Daftar ID MT5 yang Diizinkan — Trading with Logic

Repository ini dipakai untuk mengizinkan akun MT5 menggunakan EA **Trading with Logic Client Edition**.

## Cara menambahkan client

1. Buka file [allowed_ids.txt](./allowed_ids.txt).
2. Klik tombol pensil (**Edit this file**).
3. Tambahkan Login ID MT5 client pada baris baru.
4. Klik **Commit changes** untuk menyimpan.

Contoh isi file:

```text
# Daftar Login ID MT5 yang boleh menggunakan EA
12345678
87654321
11223344
```

**Cukup satu Login ID MT5 per baris.** Tidak perlu License Key, Python, hash, nama broker, atau nama server.

## Cara mencabut akses client

Hapus baris Login ID client dari `allowed_ids.txt`, lalu klik **Commit changes**. Saat EA memeriksa ulang daftar dari GitHub, Login ID tersebut tidak lagi diizinkan.

## Hal penting

- Daftar dibaca EA dari file `allowed_ids.txt` pada branch `main`.
- EA memeriksa ulang daftar setiap 6 jam.
- Jika GitHub tidak bisa diakses, EA memakai masa toleransi offline sampai 24 jam setelah pemeriksaan sukses terakhir.
- Jika ID tidak terdaftar, EA memblokir entry baru dan membatalkan pending order milik EA; posisi yang sudah terbuka tetap dikelola.
- EA harus mengizinkan WebRequest ke `https://raw.githubusercontent.com` pada pengaturan MT5.

## Privasi

Repository ini bersifat **PUBLIC**. Artinya semua Login ID yang ditulis di `allowed_ids.txt` dapat dilihat siapa saja. Jangan masukkan nama, nomor telepon, password, nomor rekening, atau informasi pribadi lain ke file tersebut.

Sistem ini mengikat lisensi berdasarkan **Login ID MT5 saja**. Jika dua broker memiliki Login ID yang sama, keduanya akan cocok dengan daftar yang sama. Ini adalah konsekuensi dari penggunaan ID saja tanpa nama server.

## File yang digunakan EA

`allowed_ids.txt` — daftar Login ID yang diizinkan. Satu ID per baris. Baris kosong dan baris komentar yang diawali `#` atau `; ` akan diabaikan.
