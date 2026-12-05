# PandUsaha

> Pendamping digital yang membantu pemilik UMKM memahami kebutuhan perizinan dan pajak lewat percakapan.

**Acara:** AI Connect 2026
**Live Demo:** https://ai-connect-pandusaha.awr-cloud.site/
**Pitch Deck / Video:** *WIP*

---

## Latar Belakang & Masalah

Banyak pemilik usaha mikro dan kecil mengurus administrasi sendiri tanpa memahami istilah hukum atau pajak.

* **Tidak tahu harus mulai dari mana:** NIB, izin, sertifikasi, dan pajak terasa bercampur.
* **Istilah resmi sulit dipahami:** panduan yang ada jarang menyesuaikan kondisi usaha.

## Solusi Kami

Pemilik usaha langsung bercerita lewat chat, lalu Pandu membantu memetakan langkahnya.

* **Coba tanpa akun:** 3 pesan gratis. Setelah itu muncul ajakan daftar atau masuk, dan percakapan ikut pindah ke akun.
* **Chat bebas dengan AI:** riwayat tersimpan; ringkasan kebutuhan tersedia bila `GROQ_API_KEY` diisi.
* **Jawaban bersumber aturan:** layanan RAG di `ai-service/` menjawab dari dokumen peraturan, dengan pilihan balasan cepat dan input suara.

PandUsaha memberi informasi awal, bukan keputusan resmi pemerintah atau pengganti konsultan.

## Arsitektur & Tech Stack

* **Frontend:** React 19, TypeScript, Inertia, Tailwind CSS 4
* **Backend:** Laravel 12 (PHP 8.2+)
* **Database:** MySQL 8
* **AI:** layanan Python (FastAPI, RAG, Groq) di [ai-service/](ai-service/README.md), dipanggil Laravel lewat `AI_SERVICE_URL`

## Cara Menjalankan di Lokal

Butuh PHP, Composer, Node.js, dan MySQL (misalnya dari Laragon).

```bash
composer install
npm install
cp .env.example .env
php artisan key:generate
mysql -uroot -e "CREATE DATABASE pandusaha"
php artisan migrate
```

Chat memakai layanan AI yang sudah online (`AI_SERVICE_URL`). Isi `GROQ_API_KEY` hanya bila ingin fitur ringkasan. Lalu jalankan di dua terminal:

```bash
php artisan serve
npm run dev
```

Buka http://localhost:8000. Email atur ulang kata sandi ditulis ke `storage/logs/laravel.log` (`MAIL_MAILER=log`).

## Menampilkan lewat ngrok

Jangan jalankan `npm run dev` saat memakai ngrok. Build dulu asetnya, lalu buka dua terminal:

```bash
npm run build
php artisan serve --port=8000
```

```bash
ngrok http 8000
```

Bagikan alamat `https://...` yang tampil. Pastikan `APP_DEBUG=false` di `.env` selama aplikasi terbuka ke internet.

## Memasang sebagai aplikasi (PWA)

Butuh `https` (misalnya lewat ngrok) atau `localhost`, dan aset hasil `npm run build`.

* **Android / desktop Chrome atau Edge:** menu browser, lalu "Instal aplikasi" atau "Tambahkan ke layar utama".
* **iPhone (Safari):** tombol Bagikan, lalu "Tambahkan ke Layar Utama".

Tanpa internet aplikasi hanya menampilkan halaman "Tidak ada koneksi"; chat tidak disimpan di perangkat.

## Pengingat dokumen (notifikasi push)

1. **Khusus Windows, sekali saja:** atur `OPENSSL_CONF` ke berkas `extras\ssl\openssl.cnf` di folder PHP, lalu buka terminal baru.

   ```powershell
   setx OPENSSL_CONF "$(Split-Path (Get-Command php).Source)\extras\ssl\openssl.cnf"
   ```

2. `php artisan migrate`, lalu `php artisan push:keys` dan salin kedua baris hasilnya ke `.env`.
3. `npm run build` (notifikasi tidak aktif dalam mode `npm run dev`).
4. Pengingat dikirim tiap pukul 08.00 selama `php artisan schedule:work` berjalan. Untuk mencoba sekarang: `php artisan reminders:send`.

## Pengujian

```bash
php artisan test
npx tsc --noEmit
npm run build
```

## Belum Tersedia

Dokumen Saya, lampiran chat, Bahasa Jawa, glosarium, notifikasi dan pengingat, ekspor PDF, laporkan jawaban.

Ketentuan Layanan, dan Kebijakan Privasi masih draf dan belum ditinjau ahli.
