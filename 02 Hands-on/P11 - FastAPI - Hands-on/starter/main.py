from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API KRS")

# NIM 123140062: A = digit terakhir = 2, B = digit kedua dari belakang = 6
A = 2
B = 6
BATAS_DEFAULT = 5 + A  # 7 SKS

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

# CORS untuk halaman KRS Next.js dari P7 (port 3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/matkul")
def daftar_matkul(sks: int | None = None, batas: int = BATAS_DEFAULT):
    """Daftar mata kuliah, bisa disaring SKS dan dibatasi (bawaan 7)."""
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}"}
