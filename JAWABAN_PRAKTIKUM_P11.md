# Jawaban Praktikum P11 - Kerangka Kerja FastAPI

Nama: Nabila Ramadhani Mujahidin (NIM 123140062)
Mata kuliah: IF25-22014 Pengembangan Aplikasi Web
Repository: https://github.com/nblable/123140062_Praktikum_PAW

Konfigurasi NIM:

- A = digit terakhir NIM = **2**
- B = digit kedua dari belakang NIM = **6**
- Batas SKS bawaan GET /matkul = 5 + A = **7 SKS**

Data mata kuliah disimpan di list Python (`DATA`) dan hilang saat server dimatikan. Tidak memakai PostgreSQL karena itu materi P12.

## Ringkasan pekerjaan

- Melengkapi `02 Hands-on/P11 - FastAPI - Hands-on/starter/main.py` (TODO 1-4 + CORS).
- Menambah pengujian `starter/tests/test_main.py` (18 test, semuanya lulus).
- Melengkapi halaman KRS Next.js dari P7 (`app/page.js`, `components/KartuMatkul.js`, `components/FormMatkul.js`, halaman detail) agar memakai API FastAPI.
- Menguji frontend dan backend langsung di browser (Edge headless melalui Playwright).

---

## Bagian 1 - Menjalankan server FastAPI

### 1.1 Cara menjalankan

Dari folder `02 Hands-on/P11 - FastAPI - Hands-on/starter`:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
fastapi dev main.py
```

Server berjalan di `http://localhost:8000`.

### 1.2 Endpoint `/` dan `/docs`

Hasil `GET /`:

```json
{"pesan": "API KRS berjalan"}
```

- `GET /` -> HTTP 200.
- `GET /docs` -> HTTP 200, halaman Swagger UI tampil dan daftar endpoint bisa dicoba dengan tombol Execute.

### 1.3 Memasang CORS

Kode yang dipakai:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Bukti header dari server:

```text
HTTP/1.1 200 OK
access-control-allow-origin: http://localhost:3000
```

### 1.4 Console browser sebelum dan sesudah CORS

Pengujian dilakukan dengan Next.js di `localhost:3000`. Untuk kondisi "sebelum CORS", saya menjalankan salinan API tanpa middleware CORS di port 8001, lalu mengarahkan frontend ke sana. Untuk kondisi "sesudah CORS", frontend diarahkan ke API P11 di port 8000.

Sebelum CORS (gagal):

```text
Access to fetch at 'http://localhost:8001/matkul' from origin 'http://localhost:3000'
has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present
on the requested resource.
Failed to load resource: net::ERR_FAILED
```

Halaman juga menampilkan pesan "Tidak bisa terhubung ke http://localhost:8001. Pastikan server FastAPI sudah berjalan."

Sesudah CORS (berhasil): tidak ada lagi pesan CORS di Console, data 4 mata kuliah muncul, dan total SKS terbaca 11. Pesan `Failed to load resource: 404` yang tersisa hanya permintaan `favicon.ico` bawaan browser, bukan dari API.

Alasan: port 3000 dan 8000 adalah asal (origin) yang berbeda, jadi browser hanya mau menerima respons kalau server mengirim header `Access-Control-Allow-Origin` untuk asal frontend.

---

## Bagian 2 - Routing path dan query parameter

### 2.1 GET /matkul dengan batas bawaan 7 SKS

Implementasi:

```python
@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = BATAS_DEFAULT):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]
```

`BATAS_DEFAULT = 5 + A = 7`.

Hasil `GET /matkul` (HTTP 200):

```json
[
  {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
  {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
  {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
  {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2}
]
```

Hasil `GET /matkul?sks=3` (HTTP 200): 3 mata kuliah dengan SKS 3.
Hasil `GET /matkul?sks=7` (HTTP 200): `[]` karena tidak ada mata kuliah 7 SKS.

### 2.2 GET /matkul/{kode}

```python
@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
```

- `GET /matkul/IF25-21099` -> HTTP 200, data Kerja Praktik.
- `GET /matkul/IF00-00000` -> HTTP 404 dengan `{"detail": "Mata kuliah tidak ditemukan"}`.

### 2.3 Query `sks=tiga` -> 422

```text
HTTP/1.1 422 Unprocessable Content

{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["query", "sks"],
      "msg": "Input should be a valid integer, unable to parse string as an integer",
      "input": "tiga"
    }
  ]
}
```

Artinya: parameter `sks` harus bilangan bulat, sedangkan `"tiga"` bukan angka. FastAPI menolak sebelum fungsi endpoint dijalankan.

### 2.4 GET /halo/{nama}

```python
@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}"}
```

`GET /halo/Nabila` -> HTTP 200:

```json
{"pesan": "Halo, Nabila"}
```

---

## Bagian 3 - Request dan response model

### 3.1 Model MatkulIn dan MatkulOut

```python
class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    """Bentuk data yang dikirim balik, sama dengan format DATA starter."""
```

- `kode`: wajib, harus berpola `IF00-00000` (IF + 2 digit + tanda hubung + 5 digit).
- `nama`: wajib, minimal 3 karakter.
- `sks`: wajib, bilangan bulat 1 sampai 6.

Catatan: modul 11 menampilkan `MatkulOut` dengan tambahan `id`. Data starter P11 tidak memiliki `id`, dan lembar meminta format data starter dipertahankan, jadi `MatkulOut` saya samakan dengan `DATA` (`kode`, `nama`, `sks`). Kolom `id` akan relevan saat data pindah ke PostgreSQL di P12.

### 3.2 POST /matkul

```python
@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(m: MatkulIn):
    if any(item["kode"] == m.kode for item in DATA):
        raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")
    DATA.append(m.model_dump())
    return DATA[-1]
```

- POST valid -> HTTP 201, data baru masuk ke `DATA`.
- POST dengan kode yang sudah ada -> HTTP 409, `{"detail": "Mata kuliah IF25-22014 sudah ada"}`.

### 3.3 Empat kasus validasi 422

| Kasus | Body | `loc` | `msg` |
|---|---|---|---|
| Kode tidak sesuai pola | `{"kode":"IF25-2201","nama":"Kode Salah","sks":3}` | `["body","kode"]` | `String should match pattern '^IF\d{2}-\d{5}$'` |
| Nama terlalu pendek | `{"kode":"IF25-21021","nama":"AB","sks":3}` | `["body","nama"]` | `String should have at least 3 characters` |
| SKS di bawah batas | `{"kode":"IF25-21022","nama":"SKS Nol","sks":0}` | `["body","sks"]` | `Input should be greater than or equal to 1` |
| SKS di atas batas | `{"kode":"IF25-21023","nama":"SKS Sembilan","sks":9}` | `["body","sks"]` | `Input should be less than or equal to 6` |

Semua kasus di atas mengembalikan HTTP 422, dan data tidak bertambah karena fungsi endpoint tidak dijalankan saat validasi gagal.

### 3.4 PUT /matkul/{kode}

```python
@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, m: MatkulIn):
    for i, item in enumerate(DATA):
        if item["kode"] == kode:
            if m.kode != kode and any(x["kode"] == m.kode for x in DATA):
                raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")
            DATA[i] = m.model_dump()
            return DATA[i]
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
```

Hasil uji: `PUT /matkul/IF25-21020` dengan body valid -> HTTP 200 dan data terbaru langsung terlihat pada GET berikutnya. `PUT` ke kode yang tidak ada -> HTTP 404. Kalau kode di body diubah menjadi kode milik mata kuliah lain -> HTTP 409.

---

## Bagian 4 - REST, keamanan, dan Next.js

### 4.1 Lima endpoint CRUD

| Metode dan path | Tindakan | Status berhasil | Status gagal |
|---|---|---|---|
| GET /matkul | daftar, bisa disaring `?sks=` | 200 | 422 bila `sks` bukan angka |
| GET /matkul/{kode} | detail satu mata kuliah | 200 | 404 |
| POST /matkul | tambah | 201 | 409 duplikat, 422 body salah |
| PUT /matkul/{kode} | ubah | 200 | 404, 409, 422 |
| DELETE /matkul/{kode} | hapus | 204 | 404 |

Implementasi DELETE:

```python
@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str):
    for i, item in enumerate(DATA):
        if item["kode"] == kode:
            DATA.pop(i)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
```

### 4.2 Hasil pengujian backend

`pytest -q` di folder starter:

```text
..................                                                       [100%]
18 passed in 1.62s
```

Uji langsung dengan server berjalan:

| Uji | Hasil |
|---|---|
| GET / | 200 |
| GET /docs | 200 |
| GET /matkul | 200, 4 data |
| GET /matkul?sks=3 | 200, 3 data |
| GET /matkul?sks=7 | 200, `[]` |
| GET /matkul?sks=tiga | 422, `loc ["query","sks"]` |
| GET /matkul/IF25-21099 | 200 |
| GET /matkul/IF00-00000 | 404 |
| GET /halo/Nabila | 200, `{"pesan":"Halo, Nabila"}` |
| POST valid | 201 |
| POST kode duplikat | 409 |
| POST kode salah / nama pendek / SKS 0 / SKS 9 | 422 |
| PUT valid | 200 |
| PUT kode tidak ada | 404 |
| DELETE valid | 204 |
| DELETE kode sama lagi | 404 |

Test otomatis juga memeriksa bahwa jumlah `DATA` tidak berubah saat request ditolak, bahwa data benar-benar berubah setelah PUT, dan bahwa data hilang setelah DELETE.

### 4.3 Integrasi CORS dan halaman KRS P7

Frontend P7 memakai Next.js 15 App Router. Yang saya ubah:

- `lib/api.js`: alamat API `http://localhost:8000` dan fungsi `ambilMatkul`, `ambilMatkulSatu`, `simpanMatkul`, `hapusMatkul`.
- `app/page.js`: memuat daftar dari API, filter SKS, total SKS, formulir tambah, tombol ubah/hapus.
- `components/KartuMatkul.js` dan `kartu.module.css`: kartu mata kuliah dengan tautan detail.
- `components/FormMatkul.js` dan `form.module.css`: formulir terkendali dan pesan error per kolom.
- `app/matkul/[kode]/page.js`: halaman detail yang memanggil GET /matkul/{kode}.

Hasil uji browser (Edge headless):

| Skenario | Hasil |
|---|---|
| Buka localhost:3000 | 4 kartu tampil, total 11 SKS |
| Tambah valid | pesan "Mata kuliah berhasil disimpan (201)." dan kartu menjadi 5 |
| Tambah kode duplikat | pesan "Mata kuliah IF25-22014 sudah ada" |
| Ubah nama dan SKS | pesan "Mata kuliah berhasil diperbarui." dan kartu menampilkan data baru |
| Buka detail | URL `/matkul/IF25-21020`, tabel berisi kode, nama, SKS terbaru |
| Hapus | pesan "... berhasil dihapus (204)." dan kartu kembali menjadi 4 |

### 4.4 Penanganan validasi 422 pada formulir

Di `FormMatkul.js`, respons 422 dibaca sebagai JSON, lalu setiap item `detail` dipetakan ke kolom berdasarkan `loc`:

```js
for (const item of galat.detail) {
  const kolom = item.loc?.[item.loc.length - 1];
  if (KOLOM.includes(kolom) && !perKolom[kolom]) {
    perKolom[kolom] = item.msg;
  }
}
```

Pesan ditampilkan pada `<p role="alert">` tepat di bawah input `kode`, `nama`, atau `sks`. Saat pengguna mengetik ulang pada kolom itu, pesan kolom tersebut langsung dihapus (`delete baru[name]`). Kesalahan lain seperti 409 ditampilkan sebagai pesan umum di dalam formulir.

Hasil uji satu request berisi tiga kesalahan sekaligus:

```text
String should match pattern '^IF\d{2}-\d{5}$'   (di bawah input kode)
String should have at least 3 characters        (di bawah input nama)
Input should be less than or equal to 6         (di bawah input sks)
```

Setelah ketiga input diperbaiki, jumlah pesan error di formulir menjadi 0, lalu submit menghasilkan 201.

---

## File yang diubah

Backend:

- `02 Hands-on/P11 - FastAPI - Hands-on/starter/main.py`
- `02 Hands-on/P11 - FastAPI - Hands-on/starter/requirements.txt`
- `02 Hands-on/P11 - FastAPI - Hands-on/starter/tests/test_main.py`
- `02 Hands-on/P11 - FastAPI - Hands-on/starter/.gitignore`

Frontend:

- `02 Hands-on/P7 - React JS - Hands-on/starter/app/page.js`
- `02 Hands-on/P7 - React JS - Hands-on/starter/app/matkul/[kode]/page.js`
- `02 Hands-on/P7 - React JS - Hands-on/starter/components/KartuMatkul.js`
- `02 Hands-on/P7 - React JS - Hands-on/starter/components/FormMatkul.js`
- `02 Hands-on/P7 - React JS - Hands-on/starter/components/kartu.module.css`
- `02 Hands-on/P7 - React JS - Hands-on/starter/components/form.module.css`
- `02 Hands-on/P7 - React JS - Hands-on/starter/lib/api.js`
- `02 Hands-on/P7 - React JS - Hands-on/starter/.gitignore`
- `02 Hands-on/P7 - React JS - Hands-on/starter/package-lock.json`

Dokumentasi:

- `JAWABAN_PRAKTIKUM_P11.md`

## Cara menjalankan di Windows PowerShell

Backend:

```powershell
cd "02 Hands-on\P11 - FastAPI - Hands-on\starter"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev main.py
```

Buka `http://localhost:8000/docs`.

Frontend (terminal terpisah):

```powershell
cd "02 Hands-on\P7 - React JS - Hands-on\starter"
npm install
npm run dev
```

Buka `http://localhost:3000`.

Menjalankan test backend:

```powershell
cd "02 Hands-on\P11 - FastAPI - Hands-on\starter"
.venv\Scripts\Activate.ps1
pytest -q
```

## Yang masih perlu diverifikasi manual

- Tangkapan layar untuk LMS (Swagger `/docs`, Console browser sebelum/sesudah CORS, formulir dengan pesan 422) belum saya lampirkan sebagai gambar. Pengujian di atas dilakukan lewat browser headless dan hasil teksnya dicatat apa adanya, tetapi screenshot tetap perlu diambil sendiri saat membuka browser.
- Tampilan visual halaman KRS (warna, jarak, posisi tombol) perlu dicek sekali di browser biasa; pengujian otomatis hanya memastikan elemen dan alurnya bekerja.
- Data hanya tersimpan di memori, jadi restart server mengembalikan `DATA` ke 4 mata kuliah awal. Ini memang perilaku P11, bukan bug.

## Commit

- `3a4b65f` - feat(p11): run first FastAPI server with CORS
- `e4c3290` - feat(p11): add matkul routing and query validation
- `3533b2b` - feat(p11): add request and response models with POST matkul
- `9fa9ab3` - feat(p11): implement matkul CRUD endpoints with tests
- `c65a93a` - feat(p11): integrate KRS Next.js frontend with FastAPI
- Commit dokumentasi ini dibuat setelah laporan selesai.

Tautan commit akan aktif setelah commit di-push ke GitHub. Push belum dilakukan karena menunggu persetujuan.
