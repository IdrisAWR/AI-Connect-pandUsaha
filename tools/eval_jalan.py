"""Jalankan eval soal (tools/eval_soal.json) ke ai-service lokal (TestClient) atau URL publik.
Pakai:  python tools/eval_jalan.py [awal] [akhir] [URL]"""
import json, os, re, sys, time
soal = json.load(open(os.path.join(os.path.dirname(__file__), "eval_soal.json"), encoding="utf-8"))
a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, len(soal))
url = sys.argv[3] if len(sys.argv) > 3 else None
if url:
    import urllib.request
    def kirim(q):
        req = urllib.request.Request(url.rstrip("/") + "/tanya", data=json.dumps({"pertanyaan": q, "riwayat": []}).encode(),
                                     headers={"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req, timeout=60))
else:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ai-service"))
    from fastapi.testclient import TestClient
    import main
    c = TestClient(main.app)
    def kirim(q):
        return c.post("/tanya", json={"pertanyaan": q, "riwayat": []}).json()
lulus = 0
for s in soal[a - 1:b]:
    t = time.time(); r = kirim(s["q"]); dt = time.time() - t
    j = r.get("jawaban", "")
    ok = all(re.search(p, j, re.I) for p in s["harus"]) and not any(re.search(p, j, re.I) for p in s["jangan"])
    lulus += ok
    print(f'{s["id"]:>2} {"OK " if ok else "CEK"} {dt:4.1f}s {r.get("tahap","rag"):<11} | {j[:140]}'.replace("\n", " "), flush=True)
    time.sleep(6)
print(f"LULUS {lulus}/{b - a + 1}")
