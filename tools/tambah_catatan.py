"""Tambah / perbarui catatan kunci ke index RAG (chunks.json + embeddings.npy).

Pakai:
    python tools/tambah_catatan.py
Baca tools/catatan_kunci.json. Catatan dengan teks berawalan sama (sebelum titik dua pertama)
yang sudah ada di index akan diganti, sisanya ditambahkan di akhir. Embedding dibuat dengan
intfloat/multilingual-e5-small ("passage: " + teks, dinormalisasi) supaya cocok dengan index lama.
"""
import json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "ai-service", "rag_index")

chunks = json.load(open(os.path.join(IDX, "chunks.json"), encoding="utf-8"))
vektor = np.load(os.path.join(IDX, "embeddings.npy"))
assert len(chunks) == len(vektor), "chunks dan embeddings tidak sinkron"
baru = json.load(open(os.path.join(ROOT, "tools", "catatan_kunci.json"), encoding="utf-8"))

from sentence_transformers import SentenceTransformer
model = SentenceTransformer("intfloat/multilingual-e5-small")
emb = model.encode(["passage: " + c["teks"] for c in baru], normalize_embeddings=True).astype("float32")

kunci = lambda c: c["teks"].split(":", 1)[0].strip().lower()
posisi = {kunci(c): i for i, c in enumerate(chunks) if c["teks"].lower().startswith("catatan kunci")}
ganti = tambah = 0
for c, e in zip(baru, emb):
    if kunci(c) in posisi:
        i = posisi[kunci(c)]; chunks[i] = c; vektor[i] = e; ganti += 1
    else:
        chunks.append(c); vektor = np.vstack([vektor, e[None, :]]); tambah += 1

json.dump(chunks, open(os.path.join(IDX, "chunks.json"), "w", encoding="utf-8"), ensure_ascii=False)
np.save(os.path.join(IDX, "embeddings.npy"), vektor.astype("float32"))
print(f"diganti {ganti}, ditambah {tambah}, total {len(chunks)} potongan")
