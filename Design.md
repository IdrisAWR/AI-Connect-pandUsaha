# PandUsaha — Design System & UI/UX Specification

> **Produk:** PandUsaha  
> **Konsep visual:** Wayang Pandu Dewanata sebagai simbol penuntun yang bijaksana  
> **Fokus produk:** Membantu pemilik UMKM memahami dan menata kebutuhan perizinan usaha serta pajak melalui panduan percakapan yang mudah dipahami.  
> **Platform utama:** Web responsif, dengan pola antarmuka yang mudah diadaptasi ke mobile.

---

## 1. Gambaran Produk

PandUsaha adalah pendamping digital bagi pemilik usaha yang sering kebingungan menghadapi urusan administrasi, perizinan, dan pajak. Pengguna tidak harus memahami istilah hukum atau perpajakan terlebih dahulu. Mereka cukup menceritakan kondisi usahanya melalui percakapan, kemudian PandUsaha membantu memetakan masalah dan menyusun langkah berikutnya.

### Prinsip pengalaman

1. **Memandu, bukan menggurui.** Gunakan bahasa sehari-hari, pertanyaan bertahap, dan penjelasan singkat.
2. **Satu langkah dalam satu waktu.** Jangan menampilkan terlalu banyak formulir atau istilah teknis sekaligus.
3. **Jelas mengenai batas kemampuan.** PandUsaha memberi informasi awal dan panduan administratif, bukan pengganti konsultan hukum atau konsultan pajak.
4. **Menghargai konteks lokal.** Sediakan Bahasa Indonesia dan Bahasa Jawa, dengan istilah resmi tetap dipertahankan ketika diperlukan.
5. **Privasi sejak awal.** Jangan meminta NIK, NPWP, kata sandi, atau dokumen sensitif sebelum benar-benar dibutuhkan.

### Target pengguna

- Pemilik usaha mikro dan kecil yang mengurus administrasi sendiri.
- Pelaku usaha yang belum memahami NIB, izin usaha, sertifikasi, atau kewajiban pajak.
- Pengguna yang lebih nyaman membaca instruksi dalam Bahasa Indonesia atau Bahasa Jawa.
- Pengguna dengan literasi digital beragam, sehingga navigasi dan istilah harus sederhana.

---

## 2. Identitas dan Arah Visual

### Makna nama

**Pandu** merujuk pada peran penuntun, sedangkan **Usaha** menegaskan fokus produk. Figur Pandu Dewanata menjadi inspirasi karakter visual: sosok yang bijaksana, tenang, dan memberi arah. Karakter wayang digunakan sebagai identitas visual, bukan sebagai dekorasi di setiap komponen.

### Arah desain

**Modern heritage — hangat, tepercaya, dan membumi.** Antarmuka harus terasa seperti produk digital modern, bukan situs bertema museum atau ornamen tradisional yang terlalu padat.

Gunakan elemen wayang secara terukur:

- Siluet Pandu Dewanata sebagai ilustrasi utama pada halaman sambutan dan onboarding.
- Bentuk *gunungan* sebagai motif pendukung untuk empty state, pemisah bagian, atau ilustrasi proses.
- Motif batik geometris sebagai tekstur tipis pada area tertentu, bukan sebagai latar seluruh halaman.
- Ornamen garis menyerupai ukiran wayang pada border atau aksen visual kecil.
- Hindari menempatkan ilustrasi wayang di belakang teks, tabel, atau formulir yang membutuhkan fokus tinggi.

### Palet warna

| Token | Hex | Penggunaan |
|---|---|---|
| `pandu-ink` | `#24352F` | Teks utama, sidebar, heading |
| `pandu-green` | `#315C4B` | Tombol utama, navigasi aktif |
| `pandu-green-soft` | `#E8F0EB` | Latar sorotan, chip aktif |
| `pandu-gold` | `#C69A4A` | Aksen identitas, ikon penting |
| `pandu-clay` | `#B96F50` | Aksen sekunder, perhatian |
| `pandu-cream` | `#F7F4EC` | Latar halaman |
| `surface` | `#FFFFFF` | Kartu dan formulir |
| `text-primary` | `#26312C` | Teks utama |
| `text-secondary` | `#69746D` | Deskripsi dan label sekunder |
| `border` | `#E5E8E2` | Garis batas |
| `success` | `#2F7655` | Status berhasil |
| `warning` | `#A96B20` | Status perlu perhatian |
| `danger` | `#B84D45` | Error atau tindakan berisiko |

**Aturan warna:** Gunakan latar krem dan permukaan putih sebagai dasar. Hijau tua menjadi warna aksi utama. Emas hanya aksen, jangan digunakan sebagai warna teks kecil di atas latar putih karena kontrasnya rendah.

### Tipografi

- **UI dan isi:** Plus Jakarta Sans atau Inter.
- **Heading editorial:** Lora atau DM Serif Display, digunakan terbatas pada judul halaman sambutan atau section hero.
- **Bahasa Jawa:** Gunakan font UI yang mendukung karakter Latin dengan baik. Aksara Jawa tidak menjadi pilihan default agar antarmuka tetap mudah dibaca; dapat dipertimbangkan sebagai fitur lanjutan.

Skala dasar:

| Elemen | Ukuran | Bobot |
|---|---:|---|
| Hero title | 36–44 px | 700 |
| Page title | 28–32 px | 700 |
| Section title | 18–22 px | 600 |
| Body | 14–16 px | 400 |
| Label | 12–14 px | 600 |
| Caption | 12 px | 400 |

### Bentuk dan komponen

- Radius kartu: 16 px.
- Radius input dan tombol: 10–12 px.
- Tinggi tombol utama: minimal 44 px.
- Tinggi input: 48 px.
- Gunakan shadow sangat halus; utamakan border dan jarak antarelemen.
- Ikon menggunakan gaya outline yang konsisten.
- Ilustrasi wayang menggunakan warna solid atau garis sederhana, bukan efek 3D glossy.

---

## 3. Arsitektur Informasi

### Struktur halaman

```text
PandUsaha
├── Sambutan / Welcome
├── Autentikasi
│   ├── Daftar Akun
│   ├── Masuk
│   └── Lupa Kata Sandi
└── Aplikasi (setelah login)
    ├── Beranda
    ├── Konsultasi
    │   ├── Chat Baru
    │   ├── Ringkasan Konsultasi
    │   └── Riwayat Konsultasi
    ├── Perizinan Usaha
    │   ├── Pemetaan Kebutuhan Izin
    │   ├── Checklist Dokumen
    │   └── Detail Panduan
    ├── Pajak
    │   ├── Pemetaan Kewajiban
    │   ├── Kalender / Pengingat
    │   └── Detail Panduan
    ├── Dokumen Saya
    ├── Bahasa & Terjemahan
    ├── Notifikasi
    └── Profil & Pengaturan
```

### Navigasi utama

Untuk desktop, gunakan sidebar kiri dengan menu:

1. Beranda
2. Konsultasi
3. Perizinan Usaha
4. Pajak
5. Dokumen Saya
6. Bahasa & Terjemahan

Area bawah sidebar berisi bantuan, profil, dan tombol keluar.

Untuk mobile, gunakan bottom navigation dengan lima item: **Beranda**, **Konsultasi**, **Perizinan**, **Pajak**, dan **Akun**. Menu Dokumen dan Bahasa dapat diakses dari halaman Akun atau shortcut di Beranda.

---

## 4. Alur Pengguna Utama

```mermaid
flowchart TD
    A[Pengguna membuka PandUsaha] --> B[Halaman Sambutan]
    B --> C{Sudah memiliki akun?}
    C -- Belum --> D[Daftar Akun]
    C -- Sudah --> E[Masuk]
    D --> F[Verifikasi akun]
    E --> G[Beranda]
    F --> H[Profil usaha singkat]
    H --> G
    G --> I[Mulai konsultasi]
    I --> J[Pilih topik: Perizinan / Pajak / Lainnya]
    J --> K[Pandu mengajukan pertanyaan bertahap]
    K --> L[Ringkasan masalah]
    L --> M[Rekomendasi langkah dan checklist]
    M --> N[Simpan ke riwayat / Dokumen Saya]
```

**Ketentuan akses:** Pengguna baru harus membuat akun atau masuk sebelum menggunakan fitur aplikasi. Tidak ada akses penuh sebagai tamu. Berikan penjelasan singkat tentang manfaat akun sebelum meminta data.

---

## 5. Spesifikasi Halaman

### 5.1 Halaman Sambutan — First Launch

**Tujuan:** Memperkenalkan manfaat PandUsaha dan mengarahkan pengguna untuk membuat akun.

**Komposisi desktop:**

- Latar `pandu-cream`.
- Area kiri: logo PandUsaha, headline, penjelasan singkat, tombol aksi.
- Area kanan: ilustrasi siluet Pandu Dewanata dengan elemen *gunungan* dan pola batik minimal.
- Bagian bawah: tautan Masuk, Kebijakan Privasi, dan Ketentuan Layanan.

**Komposisi mobile:**

- Logo di bagian atas.
- Ilustrasi lebih kecil di tengah.
- Headline dan deskripsi ringkas.
- Tombol Daftar Akun selebar layar, kemudian tautan Masuk.

**Contoh konten:**

- Eyebrow: `PENDAMPING USAHA`
- Headline: **Urusan usaha lebih jelas, langkah jadi terarah.**
- Deskripsi: `Ceritakan kendala perizinan atau pajak usahamu. PandUsaha membantu menyusun informasi dan langkah yang perlu kamu lakukan.`
- Tombol utama: **Daftar Akun**
- Tombol sekunder: **Masuk**
- Catatan: `Pendaftaran singkat. Data usaha dapat dilengkapi nanti.`

**Interaksi:**

- Klik Daftar Akun membuka halaman registrasi.
- Klik Masuk membuka halaman login.
- Ilustrasi tidak boleh menghalangi tombol atau membuat waktu muat menjadi berat.

### 5.2 Halaman Daftar Akun

**Tujuan:** Membuat akun dengan proses sesingkat mungkin.

**Field yang disarankan:**

| Field | Tipe | Ketentuan |
|---|---|---|
| Nama lengkap | Text | Wajib |
| Nama usaha | Text | Opsional pada tahap awal |
| Email atau nomor telepon | Email / phone | Minimal satu metode kontak yang valid |
| Kata sandi | Password | Tampilkan aturan sebelum pengguna mengisi |
| Persetujuan | Checkbox | Wajib menyetujui Ketentuan dan Kebijakan Privasi |

Jangan meminta NIK, NPWP, nomor rekening, atau mengunggah dokumen legalitas pada tahap registrasi.

**Elemen halaman:**

- Judul: `Buat akun PandUsaha`
- Deskripsi: `Mulai dengan data dasar. Informasi usaha lainnya bisa ditambahkan setelah masuk.`
- Tombol: `Buat Akun`
- Tautan bawah: `Sudah memiliki akun? Masuk`
- Sediakan indikator tampil/sembunyikan kata sandi dan pesan error yang spesifik.

**Keadaan sistem:** loading saat submit, error validasi per field, notifikasi pendaftaran berhasil, dan instruksi verifikasi apabila verifikasi email/nomor telepon digunakan.

### 5.3 Halaman Masuk

**Field:** email/nomor telepon dan kata sandi.

**Elemen:** logo, judul `Selamat datang kembali`, tombol `Masuk`, tautan `Lupa kata sandi?`, serta tautan ke pendaftaran.

Pertahankan tampilan sederhana. Jangan menambahkan login sosial sebagai kewajiban; jadikan opsi tambahan bila sudah didukung sistem.

### 5.4 Beranda / Dashboard

**Tujuan:** Memberi gambaran kondisi usaha dan jalan pintas ke tindakan terpenting.

**Susunan konten:**

1. Sapaan personal: `Sugeng rawuh` atau `Selamat datang`, sesuai bahasa aktif.
2. Kartu utama: **Ada kendala perizinan atau pajak?** dengan tombol `Mulai Konsultasi`.
3. Ringkasan status: jumlah konsultasi, checklist yang belum selesai, dan pengingat terdekat. Tampilkan hanya data yang benar-benar tersedia.
4. Shortcut: Perizinan Usaha, Pajak, Dokumen Saya, Bahasa.
5. Aktivitas terbaru: konsultasi yang terakhir disimpan.
6. Tips singkat: informasi administratif dengan tanggal pembaruan dan sumber resmi.

**Empty state pengguna baru:**

- Ilustrasi kecil gunungan atau Pandu.
- Judul: `Belum ada aktivitas usaha.`
- Deskripsi: `Mulai dengan menceritakan kebutuhan usahamu. Pandu akan membantu memetakan langkah awal.`
- Tombol: `Mulai Konsultasi`.

Jangan menampilkan grafik atau angka contoh seolah-olah merupakan data nyata.

### 5.5 Halaman Konsultasi / Chat

**Tujuan:** Membantu pemilik usaha mengungkapkan keluhan terkait perizinan, pajak, dan administrasi tanpa harus mengetahui istilah teknis.

**Tampilan desktop:**

- Header: `Konsultasi dengan Pandu` dan status privasi.
- Area tengah: percakapan dengan lebar baca yang nyaman.
- Panel samping opsional: topik konsultasi, ringkasan usaha, atau langkah yang sudah disarankan.
- Composer di bawah: input pesan, tombol lampiran, dan tombol kirim.

**Tampilan mobile:**

- Header ringkas dengan tombol kembali dan judul.
- Percakapan memenuhi layar.
- Composer menempel di bagian bawah tanpa menutupi pesan.
- Panel samping berubah menjadi bottom sheet atau halaman detail.

**Pesan pembuka:**

`Halo, aku Pandu. Aku akan membantu memahami kendala administrasi usahamu. Saat ini, hal apa yang paling ingin kamu selesaikan?`

**Quick replies awal:**

- `Saya belum punya NIB`
- `Saya bingung mengurus izin usaha`
- `Saya belum paham pajak usaha`
- `Saya punya masalah dengan dokumen`
- `Saya punya kendala lainnya`

**Alur pertanyaan bertahap:**

1. **Topik:** `Kendala ini paling dekat dengan urusan apa?` — Perizinan, Pajak, Sertifikasi, atau Lainnya.
2. **Jenis usaha:** `Usaha Anda bergerak di bidang apa?` — Makanan/minuman, perdagangan, jasa, produksi, kerajinan, atau lainnya.
3. **Tahap usaha:** `Usaha sudah berjalan atau masih dalam tahap persiapan?`
4. **Kondisi saat ini:** `Dokumen apa yang sudah dimiliki?` — NIB, NPWP, sertifikat/izin lain, belum ada, atau belum tahu.
5. **Keluhan utama:** `Bagian mana yang membuat Anda kesulitan?` — Tidak tahu prosedur, persyaratan dokumen, biaya, proses tertunda, pelaporan, atau lainnya.
6. **Lokasi umum:** `Usaha berada di kabupaten/kota mana?` Minta wilayah umum saja di tahap awal; jangan meminta alamat rumah.
7. **Prioritas:** `Apakah ada tenggat waktu yang perlu diperhatikan?`

Pertanyaan harus menyesuaikan jawaban sebelumnya. Jangan menampilkan seluruh daftar pertanyaan sekaligus. Izinkan pengguna menjawab dengan teks bebas, melewati pertanyaan opsional, atau mengoreksi jawaban.

**Struktur jawaban Pandu:**

- `Yang saya pahami`: ringkasan kendala pengguna.
- `Kemungkinan kebutuhan`: jenis izin/kewajiban yang mungkin relevan, disertai keterangan apabila masih perlu verifikasi.
- `Langkah berikutnya`: 2–4 langkah yang dapat dilakukan.
- `Dokumen yang perlu disiapkan`: checklist, jika relevan.
- `Sumber resmi`: tautan ke situs/lembaga pemerintah yang relevan, dengan tanggal pembaruan informasi bila tersedia.
- Aksi: `Simpan Ringkasan`, `Lanjut Bertanya`, `Perbaiki Jawaban`.

**Contoh kartu ringkasan:**

```text
Ringkasan kendala
Topik          Perizinan usaha
Jenis usaha    Makanan dan minuman
Tahap usaha    Sudah berjalan
Kondisi        Belum memiliki NIB
Lokasi         Kabupaten/Kota yang dipilih pengguna

Langkah awal
1. Pastikan data dasar usaha sudah tersedia.
2. Periksa jenis kegiatan usaha yang sesuai.
3. Ikuti panduan pendaftaran melalui kanal resmi OSS.

Catatan: Persyaratan dapat berbeda sesuai kegiatan dan kondisi usaha.
```

**Composer dan lampiran:**

- Placeholder: `Ceritakan kendala usahamu...`
- Tombol kirim dengan label aksesibel.
- Lampiran hanya untuk tipe file yang diizinkan.
- Tampilkan nama file, ukuran, status unggah, dan tombol hapus sebelum dikirim.
- Minta persetujuan sebelum file diproses.
- Peringatkan pengguna untuk menyamarkan data yang tidak diperlukan.

**Keamanan dan kepercayaan pada chat:**

- Tampilkan keterangan: `Jangan kirim kata sandi, OTP, atau data pribadi yang tidak diperlukan.`
- Jangan menyatakan bahwa izin pasti disetujui atau pajak pasti bebas.
- Bedakan fakta, kemungkinan, dan hal yang perlu dikonfirmasi.
- Informasi yang dapat berubah harus merujuk ke sumber resmi dan memiliki tanggal pembaruan.
- Sediakan tombol laporkan jawaban dan opsi menghapus percakapan.

### 5.6 Halaman Perizinan Usaha

**Tujuan:** Menampilkan kebutuhan perizinan dalam bentuk yang dapat ditindaklanjuti.

**Konten:**

- Ringkasan profil usaha yang digunakan untuk pemetaan.
- Kartu `Status NIB` dengan status: Belum diketahui, Belum dimiliki, Dalam proses, atau Sudah dimiliki.
- Daftar izin/sertifikasi yang mungkin relevan, bukan daftar kewajiban universal.
- Checklist persyaratan.
- Langkah pengurusan dengan estimasi hanya jika didukung sumber tepercaya.
- Tombol menuju kanal resmi terkait.

**Catatan UI:** Beri label `Perlu dikonfirmasi` pada kebutuhan yang belum pasti. Hindari warna merah untuk status yang sekadar belum diisi.

### 5.7 Halaman Pajak

**Tujuan:** Membantu pengguna memahami kewajiban dan jadwal administrasi pajak secara bertahap.

**Konten:**

- Kartu `Kondisi pajak usaha` berdasarkan informasi yang diberikan pengguna.
- Pertanyaan panduan mengenai bentuk usaha, skala/omzet dalam rentang, dan status administrasi yang relevan.
- Ringkasan istilah pajak dalam bahasa sederhana.
- Checklist administrasi dan pengingat tanggal penting, apabila datanya tersedia.
- Sumber resmi dan tanggal pembaruan.

Jangan menyimpulkan jumlah pajak terutang hanya dari data yang tidak lengkap. Bila diperlukan, tampilkan bahwa pengguna perlu memeriksa ketentuan terbaru atau berkonsultasi dengan tenaga profesional.

### 5.8 Halaman Dokumen Saya

**Tujuan:** Menjadi tempat pengguna melihat dan mengelola dokumen yang berkaitan dengan usahanya.

**Kategori awal:** Identitas usaha, perizinan, perpajakan, sertifikasi, dan dokumen pendukung.

**Fitur:**

- Daftar dokumen dengan nama, kategori, tanggal unggah, dan status.
- Filter berdasarkan kategori dan status.
- Upload, lihat detail, unduh, dan hapus.
- Pengingat tanggal kedaluwarsa hanya apabila tanggal tersebut memang tersedia dan relevan.
- Status dokumen: Lengkap, Perlu Diperbarui, Menunggu Pemeriksaan, atau Belum Diunggah.

**Privasi:** File bersifat privat per akun, akses dibatasi, dan penghapusan dijelaskan dampaknya sebelum dikonfirmasi.

### 5.9 Halaman Bahasa & Terjemahan

**Tujuan:** Memungkinkan pengguna memakai PandUsaha dalam Bahasa Indonesia atau Bahasa Jawa dan memahami istilah administrasi.

Halaman ini merupakan halaman khusus, bukan sekadar tombol kecil di footer.

**Bagian A — Bahasa aplikasi**

Tampilkan pilihan dalam bentuk kartu atau radio group:

- Bahasa Indonesia
- Basa Jawa — Ngoko
- Basa Jawa — Krama

Bahasa Indonesia menjadi pilihan awal. Setelah pengguna memilih bahasa, tampilkan preview contoh sapaan dan tombol `Terapkan Bahasa`. Simpan preferensi pada profil pengguna agar tetap digunakan saat login berikutnya.

**Bagian B — Terjemahkan teks**

- Input teks dengan label `Teks yang ingin diterjemahkan`.
- Pilihan bahasa asal dan tujuan.
- Tombol `Terjemahkan`.
- Area hasil dengan aksi `Salin Hasil`.
- Catatan: hasil terjemahan membantu memahami isi, tetapi istilah resmi dan nama dokumen dapat tetap ditulis dalam istilah aslinya.

**Bagian C — Glosarium istilah usaha**

Sediakan pencarian istilah seperti NIB, NPWP, perizinan berusaha, omzet, pelaporan pajak, dan sertifikasi. Setiap entri berisi:

- Istilah resmi.
- Penjelasan sederhana dalam Bahasa Indonesia.
- Padanan/penjelasan Bahasa Jawa.
- Contoh penggunaan.

**Contoh label antarmuka untuk Bahasa Jawa (Ngoko):**

| Bahasa Indonesia | Bahasa Jawa (Ngoko) |
|---|---|
| Beranda | Ngarep |
| Konsultasi | Konsultasi |
| Perizinan Usaha | Perizinan Usaha |
| Pajak | Pajeg |
| Dokumen Saya | Dokumenku |
| Pengaturan | Setelan |
| Simpan | Simpen |
| Kirim | Kirim |
| Bantuan | Pitulungan |
| Selamat datang | Sugeng rawuh |

**Contoh sapaan Bahasa Jawa (Krama):**

`Sugeng rawuh. Kula Pandu, badhe mbiyantu panjenengan mangertosi kabutuhan administrasi usaha.`

**Panduan kualitas terjemahan:**

- Sediakan pilihan Ngoko dan Krama karena tingkat tutur Bahasa Jawa berbeda menurut konteks dan kenyamanan pengguna.
- Jangan menerjemahkan singkatan atau nama layanan resmi seperti NIB, NPWP, OSS, DJP, dan nama lembaga.
- Gunakan istilah penjelas dalam tanda kurung bila padanan Jawa berpotensi membingungkan.
- Minta peninjauan penutur Bahasa Jawa sebelum teks dirilis ke produksi.
- Jangan mengubah bahasa isi dokumen resmi secara otomatis tanpa memberi tahu pengguna.

### 5.10 Halaman Riwayat Konsultasi

**Konten:** daftar percakapan tersimpan dengan judul, kategori, tanggal, dan ringkasan singkat.

**Aksi:** buka, ubah judul, lanjutkan, ekspor ringkasan, dan hapus. Sediakan pencarian serta filter kategori.

### 5.11 Notifikasi dan Pengingat

Tampilkan notifikasi untuk:

- Checklist yang belum selesai.
- Pengingat tanggal yang dibuat pengguna.
- Perubahan status dokumen.
- Informasi pembaruan panduan yang relevan.

Hindari notifikasi bernada mengancam. Berikan kontrol untuk mengatur kanal dan frekuensi notifikasi.

### 5.12 Profil & Pengaturan

**Bagian profil:** nama pengguna, nama usaha, bidang usaha, wilayah umum, dan metode kontak.

**Pengaturan:** bahasa, keamanan akun, notifikasi, privasi dan data, pusat bantuan, ketentuan layanan, kebijakan privasi, serta keluar akun.

---

## 6. Komponen UI yang Perlu Dibangun

| Komponen | Fungsi | Variasi/state |
|---|---|---|
| `AppSidebar` | Navigasi desktop | Default, active, collapsed |
| `MobileBottomNav` | Navigasi mobile | Active, inactive |
| `Topbar` | Judul, notifikasi, profil | Desktop/mobile |
| `PrimaryButton` | Aksi utama | Default, hover, loading, disabled |
| `SecondaryButton` | Aksi pendamping | Default, hover, disabled |
| `TextField` | Input teks | Default, focus, error, disabled |
| `PasswordField` | Input sandi | Hidden, visible, error |
| `LanguageSwitcher` | Pilih bahasa | ID, Jawa Ngoko, Jawa Krama |
| `TopicChip` | Pilihan topik chat | Default, selected |
| `ChatBubble` | Pesan pengguna/Pandu | User, assistant, system |
| `QuickReply` | Jawaban cepat | Default, selected, disabled |
| `SummaryCard` | Ringkasan konsultasi | Default, saved |
| `ChecklistItem` | Status dokumen/tindakan | Todo, in progress, done |
| `DocumentCard` | Informasi dokumen | Uploaded, pending, expired/needs review |
| `StatusBadge` | Status administratif | Neutral, success, warning, danger |
| `SourceCitation` | Tautan sumber panduan | Inline, expanded |
| `EmptyState` | Halaman tanpa data | Illustration, title, CTA |
| `Toast` | Feedback aksi | Success, error, info |
| `ConfirmDialog` | Konfirmasi tindakan penting | Delete, logout, remove file |

Semua komponen interaktif harus memiliki state fokus keyboard yang terlihat dan label yang dapat dibaca screen reader.

---

## 7. Responsif dan Layout

### Breakpoint acuan

- Mobile: `320–767 px`
- Tablet: `768–1023 px`
- Desktop: `1024 px` ke atas

### Aturan layout

- Konten utama desktop memiliki lebar baca maksimal sekitar 1200 px.
- Halaman chat membatasi lebar kolom pesan agar teks tidak terlalu panjang.
- Pada mobile, gunakan satu kolom dan hindari tabel lebar; ubah tabel menjadi kartu atau daftar.
- Formulir menggunakan label di atas field, bukan placeholder sebagai satu-satunya label.
- Tombol utama mudah dijangkau ibu jari pada layar mobile.
- Sidebar tidak boleh memaksa pengguna melakukan horizontal scroll.

---

## 8. UX Writing dan Nada Bahasa

**Karakter suara:** ramah, tenang, jelas, tidak menghakimi, dan tidak terlalu formal.

Gunakan:

- `Ceritakan kendala yang sedang kamu hadapi.`
- `Kita periksa satu per satu.`
- `Informasi ini masih perlu dikonfirmasi.`
- `Lihat panduan dari sumber resmi.`

Hindari:

- Kalimat yang menyalahkan pengguna.
- Janji seperti `izin pasti terbit` atau `pajak pasti tidak perlu dibayar`.
- Istilah teknis tanpa penjelasan.
- Klaim bahwa PandUsaha merupakan bagian dari lembaga pemerintah apabila bukan.

### Pesan batasan layanan

Tampilkan pada halaman konsultasi dan detail panduan:

`PandUsaha menyediakan informasi awal dan membantu menyusun langkah administratif. Informasi ini bukan keputusan resmi pemerintah atau pengganti konsultasi profesional. Periksa ketentuan terbaru melalui sumber resmi sebelum mengambil keputusan.`

---

## 9. Keamanan, Privasi, dan Kepercayaan

Karena produk menangani informasi usaha, perizinan, dan pajak, desain harus menampilkan rasa aman melalui perilaku sistem, bukan hanya ikon gembok.

- Terapkan akses berbasis akun untuk percakapan dan dokumen.
- Jangan tampilkan dokumen atau ringkasan privat di halaman publik.
- Minta persetujuan sebelum mengunggah atau memproses dokumen.
- Berikan kontrol untuk menghapus percakapan, dokumen, dan akun.
- Sediakan penjelasan data apa yang disimpan dan untuk tujuan apa.
- Jangan meminta OTP, kata sandi, atau data pembayaran melalui chat.
- Masking informasi sensitif pada preview bila tidak diperlukan.
- Gunakan HTTPS dan penyimpanan file privat pada implementasi.
- Catat sumber dan tanggal pembaruan pada informasi regulasi yang ditampilkan.
- Jangan gunakan dokumen pengguna untuk pelatihan model tanpa persetujuan yang jelas dan terpisah.

---

## 10. Status, Feedback, dan Empty State

Setiap aksi penting harus memberi respons yang jelas.

| Kondisi | Contoh pesan |
|---|---|
| Berhasil | `Ringkasan konsultasi berhasil disimpan.` |
| Gagal | `Belum berhasil menyimpan. Periksa koneksi lalu coba lagi.` |
| Memuat | `Pandu sedang menyiapkan panduan...` |
| Belum ada data | `Belum ada dokumen yang ditambahkan.` |
| Tidak ditemukan | `Tidak ada hasil yang cocok. Coba kata kunci lain.` |
| Perlu verifikasi | `Informasi ini perlu diperiksa kembali melalui sumber resmi.` |

Jangan mengandalkan warna saja untuk menyampaikan status. Sertakan teks dan/atau ikon.

---

## 11. Prioritas Pengembangan

### MVP — wajib ada

1. Halaman Sambutan.
2. Daftar akun, masuk, dan lupa kata sandi.
3. Beranda sederhana.
4. Chat konsultasi dengan pertanyaan bertahap dan quick replies.
5. Ringkasan hasil konsultasi yang dapat disimpan.
6. Halaman Perizinan Usaha dan Pajak berisi panduan dasar serta sumber resmi.
7. Halaman Bahasa & Terjemahan dengan Bahasa Indonesia dan Bahasa Jawa.
8. Profil, pengaturan bahasa, dan riwayat konsultasi.
9. Dasar privasi, penghapusan data, dan penanganan error.

### Tahap berikutnya

- Dokumen Saya dengan upload dan manajemen file.
- Pengingat tenggat dan kalender administrasi.
- Ekspor ringkasan konsultasi ke PDF.
- Pencarian glosarium yang lebih lengkap.
- Notifikasi multi-kanal.
- Aksara Jawa sebagai opsi tampilan apabila hasil uji pengguna menunjukkan kebutuhan.

**Saran ruang lingkup:** Jangan membuat semua fitur otomatis pada versi pertama. Prioritaskan alur daftar → konsultasi → ringkasan → panduan resmi. Halaman dokumen dan pengingat dapat dimulai dengan versi sederhana.

---

## 12. Kriteria Penerimaan Desain

Desain dianggap siap masuk implementasi apabila:

- Pengguna baru dapat memahami manfaat PandUsaha dan menemukan tombol Daftar Akun tanpa kebingungan.
- Pengguna dapat mendaftar, masuk, dan mengatur ulang kata sandi melalui keadaan sukses maupun gagal.
- Pengguna dapat memulai konsultasi dari Beranda atau halaman Konsultasi.
- Chat mengajukan pertanyaan satu per satu dan menyediakan jawaban cepat tanpa membatasi teks bebas.
- Hasil konsultasi memisahkan ringkasan, kemungkinan kebutuhan, langkah berikutnya, dan sumber resmi.
- Pengguna dapat memilih Bahasa Indonesia, Jawa Ngoko, atau Jawa Krama melalui halaman Bahasa & Terjemahan.
- Istilah resmi seperti NIB, NPWP, OSS, dan nama lembaga tidak diterjemahkan secara membingungkan.
- Navigasi berfungsi baik pada layar mobile, tablet, dan desktop.
- Seluruh formulir memiliki label, validasi, pesan error, dan state loading.
- Pengguna memahami bahwa PandUsaha adalah pendamping informasi, bukan penerbit izin atau otoritas pajak.
- Informasi dan dokumen privat hanya dapat diakses oleh akun pemiliknya.

---

## 13. Ringkasan Arah Desain

PandUsaha harus terasa seperti **pendamping usaha yang bijaksana dan dekat dengan budaya lokal**, tetapi tetap memiliki kualitas antarmuka produk digital modern. Wayang Pandu Dewanata menjadi identitas yang mudah dikenali melalui ilustrasi utama, motif gunungan, dan aksen batik yang halus. Fokus pengalaman tetap pada hal yang paling penting bagi pemilik UMKM: menceritakan masalah, memahami kebutuhan, lalu mengetahui langkah yang dapat dilakukan.

**Tagline yang disarankan:** `Pandu langkah usahamu.`
