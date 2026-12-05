---
title: Pemandu Izin RAG
emoji: 📋
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
---

# Pemandu Izin — RAG Microservice

Hybrid retrieval lokal (BM25 + FAISS, embedding `intfloat/multilingual-e5-small`) di atas 7 peraturan resmi + catatan kunci, lalu generation via Groq (`qwen/qwen3.8-27b`, fallback `gpt-oss-120b` → `gpt-oss-20b` → Gemini File Search opsional).

## 🌐 URL publik (Railway)

**Base URL:** https://ai-connect-pandusaha-production.up.railway.app

Halaman uji (buka di HP): https://ai-connect-pandusaha-production.up.railway.app/tes

| Endpoint | Fungsi |
|---|---|
| `GET {BASE_URL}/health` | cek server hidup |
| `GET {BASE_URL}/sapaan` | pesan pembuka + chips |
| `POST {BASE_URL}/tanya` | tanya jawab izin & pajak |
| `POST {BASE_URL}/transkrip` | voice note → teks |
| `{BASE_URL}/docs` | dokumentasi API interaktif |
| `{BASE_URL}/tes` | halaman uji chat + mic |

Di Laravel `.env`: `AI_SERVICE_URL={BASE_URL}` (tanpa garis miring di akhir).

## Struktur
```
main.py
requirements.txt
.env                  (copy dari .env.example, JANGAN di-commit)
rag_index/chunks.json
rag_index/faiss.index
```

## Jalankan
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # isi GROQ_API_KEY
uvicorn main:app --host 0.0.0.0 --port 8000
```
Start pertama agak lama (download model embedding ~470 MB). Cek: `GET http://localhost:8000/health`.

## Endpoint
| Method | Path | Fungsi |
|---|---|---|
| GET | `/health` | cek service hidup |
| GET | `/sapaan` | sapaan pembuka + chip awal (tanpa AI) |
| POST | `/tanya` | tanya ke RAG |

### POST /tanya
Request:
```json
{
  "pertanyaan": "Bakso",
  "riwayat": [
    {"role": "user", "text": "omzet saya 3 juta sebulan, perlu izin?"},
    {"role": "bot",  "text": "Ibu jualan makanan apa?"}
  ],
  "profil": {"jualan": "bakpia", "izin_dimiliki": ["NIB"], "masa_simpan": "5 hari"}
}
```
`profil` opsional, isinya **tanpa data pribadi** (jualan apa, izin yang sudah punya, masa simpan). Dipakai AI biar jawabannya personal, tidak disimpan di server.
Response:
```json
{
  "jawaban": "...",
  "sumber": "PP 28/2025",
  "chips": ["...", "..."],
  "model": "qwen/qwen3.8-27b",
  "dokumen": ["PP 28/2025 hal. 79", "..."],
  "retrieval_ms": 45,
  "total_s": 1.1,
  "disensor": []
}
```
Frontend cukup pakai `jawaban`, `sumber`, `chips`. Field lain buat debugging/evaluasi.

**Sensor data pribadi:** sebelum dikirim ke AI, NIK, NPWP, nomor HP, nomor rekening/kartu, dan password/PIN di `pertanyaan`, `riwayat`, dan `profil` otomatis diganti `[NIK disembunyikan]` dst. `disensor` berisi jenis data yang ketemu (misal `["NIK"]`); frontend boleh menampilkan peringatan kecil. Tidak ada yang disimpan atau dicatat di log.

## Contoh panggil dari Laravel
```php
$res = Http::timeout(30)->post(env('RAG_URL').'/tanya', [
    'pertanyaan' => $request->pertanyaan,
    'riwayat'    => $request->riwayat ?? [],
    'profil'     => $request->profil,   // opsional
]);
return $res->json();
```

## Catatan deploy
- Butuh RAM ±1–1,5 GB (model embedding + torch CPU). Free tier 512 MB kemungkinan tidak cukup.
- Untuk demo paling aman: jalankan di laptop + expose sementara (mis. ngrok / cloudflared), atau server dengan RAM ≥ 2 GB.
- Update dokumen: jalankan ulang notebook Colab → download `rag_index.zip` → ganti folder `rag_index/`.


## Deploy ke Hugging Face Spaces (gratis, tanpa kartu)
1. Daftar di huggingface.co → **New Space** → nama `pemandu-izin-rag` → SDK: **Docker** → hardware: **CPU basic (free)** → visibility boleh Public.
2. Di Space → tab **Files** → **Add file → Upload files** → upload SEMUA isi folder ini (`main.py`, `requirements.txt`, `Dockerfile`, `README.md`, folder `rag_index/`). JANGAN upload `.env`.
3. Tab **Settings → Variables and secrets → New secret**: `GROQ_API_KEY` = key Groq.
4. Tunggu build (5–15 menit, lihat tab **Logs**) sampai status **Running**.
5. URL API: `https://<username>-pemandu-izin-rag.hf.space` → cek `/health` dan `/docs`.
6. Di Laravel: `RAG_URL=https://<username>-pemandu-izin-rag.hf.space`

Catatan: Space gratis "tidur" kalau lama tidak dipakai; buka `/health` 1–2 menit sebelum demo biar bangun.


## Jalankan lokal (untuk integrasi Laravel)
```bash
cd ai-service
python -m venv venv && venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
copy .env.example .env                                # isi GROQ_API_KEY
python -m uvicorn main:app --port 8000
```
Cek: `http://127.0.0.1:8000/health`, halaman uji: `http://127.0.0.1:8000/tes`, dokumentasi API: `http://127.0.0.1:8000/docs`.

## Deploy ke Railway (dipakai sekarang)
Pakai `Dockerfile.railway` (versi ringan, mode BM25 saja, tanpa PyTorch).

| Setting | Nilai |
|---|---|
| Root Directory | `ai-service` |
| Variables | `GROQ_API_KEY` (rahasia), opsional `GROQ_API_KEY_2` / `GROQ_API_KEY_3` (kunci cadangan dari akun Groq lain), `RAILWAY_DOCKERFILE_PATH=Dockerfile.railway` |
| Networking | Generate Domain (port sesuai variabel `PORT` dari Railway) |

## Deploy ke Render (gratis, mode ringan)
Render free tier punya RAM 512 MB, jadi pakai `requirements-render.txt` (tanpa PyTorch). Service otomatis jalan di mode **BM25 saja**; akurasi 6/6 pada tes evaluasi karena catatan kunci ikut di index.

| Setting | Nilai |
|---|---|
| Root Directory | `ai-service` |
| Runtime | Python 3 |
| Build Command | `pip install -r requirements-render.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Environment | `GROQ_API_KEY` (rahasia), `BM25_ONLY=1`, `PYTHON_VERSION=3.12.8` |

Server gratis tidur setelah ±15 menit tanpa request; buka `/health` 1–2 menit sebelum demo.
