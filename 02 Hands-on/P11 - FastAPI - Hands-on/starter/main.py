from fastapi import FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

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


class MatkulIn(BaseModel):
    """Body yang diterima saat menambah atau mengubah mata kuliah."""

    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    """Bentuk data yang dikirim balik, sama dengan format DATA starter."""


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = BATAS_DEFAULT):
    """Daftar mata kuliah, bisa disaring SKS dan dibatasi (bawaan 7)."""
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}"}


@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(m: MatkulIn):
    """Tambah mata kuliah baru; kode yang sudah dipakai ditolak 409."""
    if any(item["kode"] == m.kode for item in DATA):
        raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")
    DATA.append(m.model_dump())
    return DATA[-1]


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, m: MatkulIn):
    """Ubah mata kuliah berdasarkan kode; 404 bila kodenya tidak ada."""
    for i, item in enumerate(DATA):
        if item["kode"] == kode:
            if m.kode != kode and any(x["kode"] == m.kode for x in DATA):
                raise HTTPException(
                    status_code=409, detail=f"Mata kuliah {m.kode} sudah ada"
                )
            DATA[i] = m.model_dump()
            return DATA[i]
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str):
    """Hapus mata kuliah; 204 bila berhasil, 404 bila tidak ada."""
    for i, item in enumerate(DATA):
        if item["kode"] == kode:
            DATA.pop(i)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
