# PandUsaha

> Pendamping digital yang membantu pemilik UMKM memahami kebutuhan perizinan dan pajak lewat percakapan.

**Acara:** AI Connect 2026
**Live Demo:** *WIP*
**Pitch Deck / Video:** *WIP*

---

## Latar Belakang & Masalah

Banyak pemilik usaha mikro dan kecil mengurus administrasi sendiri tanpa memahami istilah hukum atau pajak.

* **Tidak tahu harus mulai dari mana:** NIB, izin, sertifikasi, dan pajak terasa bercampur.
* **Istilah resmi sulit dipahami:** panduan yang ada jarang menyesuaikan kondisi usaha.

## Solusi Kami

Pemilik usaha langsung bercerita lewat chat, lalu Pandu membantu memetakan langkahnya.

* **Coba tanpa akun:** 3 pesan gratis. Setelah itu muncul ajakan daftar atau masuk, dan percakapan ikut pindah ke akun.
* **Chat bebas dengan AI:** riwayat tersimpan, bisa dibuatkan ringkasan kebutuhan, langkah, dan dokumen.
* **Panduan dan sumber resmi:** halaman Perizinan dan Pajak dengan tautan yang ditulis di aplikasi, bukan oleh AI.

PandUsaha memberi informasi awal, bukan keputusan resmi pemerintah atau pengganti konsultan.

## Arsitektur & Tech Stack

* **Frontend:** React 19, TypeScript, Inertia, Tailwind CSS 4
* **Backend:** Laravel 12 (PHP 8.2+)
* **Database:** MySQL 8
* **AI:** Groq API (`openai/gpt-oss-120b`, bisa diganti lewat `GROQ_MODEL`)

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

Isi `GROQ_API_KEY` di `.env`, lalu jalankan di dua terminal:

```bash
php artisan serve
npm run dev
```

Buka http://localhost:8000. Email atur ulang kata sandi ditulis ke `storage/logs/laravel.log` (`MAIL_MAILER=log`).

## Pengujian

```bash
php artisan test
npx tsc --noEmit
npm run build
```

## Belum Tersedia

Dokumen Saya, lampiran chat, Bahasa Jawa, glosarium, notifikasi dan pengingat, ekspor PDF, laporkan jawaban.

Isi panduan, Ketentuan Layanan, dan Kebijakan Privasi masih draf dan belum ditinjau ahli.
