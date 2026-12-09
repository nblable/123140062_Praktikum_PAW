# Jawaban Praktikum P12 - Basis Data PostgreSQL

| | |
|---|---|
| Nama | Nabila Ramadhani Mujahidin |
| NIM | 123140062 |
| Kelas | RA |
| Mata kuliah | IF25-22014 Pengembangan Aplikasi Web |
| Nilai A (digit terakhir NIM) | 2 |
| Nilai B (digit kedua dari belakang) | 6 |
| Repo praktikum | <https://github.com/nblable/123140062_Praktikum_PAW> |
| Repo UTS | <https://github.com/nblable/uts-paw> |

## Ringkasan pekerjaan

Semua soal dikerjakan pada PostgreSQL 19 (port 5433), basis data `krs_123140062`.
Aplikasi P11 dipindahkan dari list Python ke SQLAlchemy, lalu kolom `deskripsi`
ditambahkan lewat migrasi Alembic. Website UTS (tema Agenda Kegiatan Kampus)
juga dipindahkan dari `localStorage` ke API FastAPI dengan basis data
`uts_123140062`.

| Soal | Hasil | Commit |
|---|---|---|
| 1.1 Data diri dan 5 mata kuliah | 5 baris KRS semester 3 | [`eead549`](https://github.com/nblable/123140062_Praktikum_PAW/commit/eead549) |
| 1.2 SELECT SKS 3 dan UPDATE | Kerja Praktik 2 -> 4 SKS | [`eead549`](https://github.com/nblable/123140062_Praktikum_PAW/commit/eead549) |
| 2.1 JOIN tiga tabel | 11 baris KRS semester 3 | [`eead549`](https://github.com/nblable/123140062_Praktikum_PAW/commit/eead549) |
| 2.2 GROUP BY dan HAVING | 1 mahasiswa, total 16 SKS | [`eead549`](https://github.com/nblable/123140062_Praktikum_PAW/commit/eead549) |
| 3.1 API memakai basis data | GET/POST 200/201/409/422/404 | [`d716832`](https://github.com/nblable/123140062_Praktikum_PAW/commit/d716832) |
| 3.2 Bukti permanen | data tetap ada setelah server restart | [`d716832`](https://github.com/nblable/123140062_Praktikum_PAW/commit/d716832) |
| 4 Migrasi Alembic | kolom `deskripsi` ditambahkan | [`858bb92`](https://github.com/nblable/123140062_Praktikum_PAW/commit/858bb92) |
| Integrasi UTS | 10 agenda dari PostgreSQL | [`b970423`](https://github.com/nblable/123140062_Praktikum_PAW/commit/b970423) dan [`e62e733`](https://github.com/nblable/uts-paw/commit/e62e733) |

Berkas kode utama:

- `02 Hands-on/P12 - PostgreSQL - Hands-on/starter/query.sql`
- `02 Hands-on/P12 - PostgreSQL - Hands-on/starter/app/database.py`
- `02 Hands-on/P12 - PostgreSQL - Hands-on/starter/app/models.py`
- `02 Hands-on/P12 - PostgreSQL - Hands-on/starter/app/main.py`
- `02 Hands-on/P12 - PostgreSQL - Hands-on/starter/alembic/versions/00a3d5b9d176_tambah_kolom_deskripsi_ke_tabel_matkul.py`

Bukti mentah tersimpan di `docs/p12/`.

---

## Bagian 1 - Tingkat 1, Dasar

### 1.1 Data diri

Perintah yang dijalankan (bagian awal `query.sql`):

```sql
INSERT INTO mahasiswa (nim, nama)
VALUES ('123140062', 'Nabila Ramadhani Mujahidin')
ON CONFLICT (nim) DO NOTHING;

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT mh.id, mk.id, 3
FROM mahasiswa mh
JOIN matkul mk
  ON mk.kode IN (
    'IF25-22014', 'IF25-22017', 'IF25-21012',
    'IF25-21020', 'IF25-21099'
  )
WHERE mh.nim = '123140062'
ON CONFLICT (mahasiswa_id, matkul_id, semester) DO NOTHING;
```

Jumlah mata kuliah = 3 + (A mod 3) = 3 + (2 mod 3) = **5 mata kuliah**.

Hasil nyata dari psql:

```text
INSERT 0 1
INSERT 0 5
    nim    |            nama            |    kode    |             nama             | semester
-----------+----------------------------+------------+------------------------------+----------
 123140062 | Nabila Ramadhani Mujahidin | IF25-21012 | Basis Data                   |        3
 123140062 | Nabila Ramadhani Mujahidin | IF25-21020 | Jaringan Komputer            |        3
 123140062 | Nabila Ramadhani Mujahidin | IF25-21099 | Kerja Praktik                |        3
 123140062 | Nabila Ramadhani Mujahidin | IF25-22017 | Pengembangan Aplikasi Mobile |        3
 123140062 | Nabila Ramadhani Mujahidin | IF25-22014 | Pengembangan Aplikasi Web    |        3
(5 rows)
```

Alasan: `INSERT ... SELECT` dipakai agar id mahasiswa dan id mata kuliah diambil
langsung dari tabel, sehingga tidak perlu menebak id dan aman dijalankan ulang
karena ada `ON CONFLICT DO NOTHING`.

### 1.2 Tanya data

Query sebelum dan sesudah UPDATE:

```sql
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;

-- SELECT sebelum UPDATE
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21099';

UPDATE matkul
SET sks = 4
WHERE kode = 'IF25-21099';

-- SELECT sesudah UPDATE
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21099';
```

Hasil nyata (data dikembalikan ke 2 SKS lebih dulu agar demonstrasi jelas):

```text
    kode    |             nama             | sks
------------+------------------------------+-----
 IF25-21012 | Basis Data                   |   3
 IF25-21020 | Jaringan Komputer            |   3
 IF25-21030 | Kecerdasan Buatan            |   3
 IF25-21031 | Pemrograman Jaringan         |   3
 IF25-22017 | Pengembangan Aplikasi Mobile |   3
 IF25-22014 | Pengembangan Aplikasi Web    |   3
 IF25-21032 | Sistem Operasi               |   3
(7 rows)

    kode    |     nama      | sks
------------+---------------+-----
 IF25-21099 | Kerja Praktik |   2
(1 row)

UPDATE 1
    kode    |     nama      | sks
------------+---------------+-----
 IF25-21099 | Kerja Praktik |   4
(1 row)
```

Alasan: `WHERE kode = 'IF25-21099'` memastikan hanya satu baris yang berubah,
sehingga SKS mata kuliah lain tidak ikut tersentuh.

---

## Bagian 2 - Tingkat 2, Menengah

### 2.1 KRS lengkap

```sql
SELECT mh.nim,
       mh.nama AS mahasiswa,
       mk.nama AS mata_kuliah,
       mk.sks,
       k.semester
FROM krs k
JOIN mahasiswa mh ON mh.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
WHERE k.semester = 3
ORDER BY mh.nim, mk.nama;
```

Hasil nyata (11 baris):

```text
    nim    |         mahasiswa          |         mata_kuliah          | sks | semester
-----------+----------------------------+------------------------------+-----+----------
 123140062 | Nabila Ramadhani Mujahidin | Basis Data                   |   3 |        3
 123140062 | Nabila Ramadhani Mujahidin | Jaringan Komputer            |   3 |        3
 123140062 | Nabila Ramadhani Mujahidin | Kerja Praktik                |   4 |        3
 123140062 | Nabila Ramadhani Mujahidin | Pengembangan Aplikasi Mobile |   3 |        3
 123140062 | Nabila Ramadhani Mujahidin | Pengembangan Aplikasi Web    |   3 |        3
 124140101 | Rani                       | Basis Data                   |   3 |        3
 124140101 | Rani                       | Pengembangan Aplikasi Mobile |   3 |        3
 124140101 | Rani                       | Pengembangan Aplikasi Web    |   3 |        3
 124140102 | Bima                       | Jaringan Komputer            |   3 |        3
 124140102 | Bima                       | Pengembangan Aplikasi Web    |   3 |        3
 124150103 | Sari                       | Basis Data                   |   3 |        3
(11 rows)
```

Alasan: dua `JOIN` dibutuhkan karena tabel `krs` hanya menyimpan id, sedangkan
nama mahasiswa dan nama mata kuliah ada di tabel masing-masing.

### 2.2 Rekap

Batas total SKS = 6 + B = 6 + 6 = **12**.

```sql
SELECT mh.nim,
       mh.nama AS mahasiswa,
       SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa mh ON mh.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
GROUP BY mh.id, mh.nim, mh.nama
HAVING SUM(mk.sks) > 12
ORDER BY total_sks DESC, mh.nim;
```

Hasil nyata:

```text
    nim    |         mahasiswa          | total_sks
-----------+----------------------------+-----------
 123140062 | Nabila Ramadhani Mujahidin |        16
(1 row)
```

Alasan: `HAVING` dipakai karena penyaringan dilakukan pada hasil agregat
`SUM`, bukan pada baris tunggal seperti `WHERE`.

---

## Bagian 3 - Tingkat 3, Tantangan

### 3.1 Sambung API

Model dan dependency yang dibuat:

```python
# app/models.py
class Matkul(Base):
    __tablename__ = "matkul"
    __table_args__ = (
        CheckConstraint("sks BETWEEN 1 AND 6", name="ck_matkul_sks"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(nullable=False)
```

```python
# app/database.py
def get_db():
    """Buka satu session per request dan tutup setelah request selesai."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Endpoint GET dan POST (potongan `app/main.py`):

```python
@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(db: DB, sks: int | None = None, batas: int = 7):
    query = select(Matkul).order_by(Matkul.id)
    if sks is not None:
        query = query.where(Matkul.sks == sks)
    return db.scalars(query.limit(batas)).all()

@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(m: MatkulIn, db: DB):
    if db.scalar(select(Matkul).where(Matkul.kode == m.kode)):
        raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")

    baru = Matkul(**m.model_dump())
    db.add(baru)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")
    db.refresh(baru)
    return baru
```

Hasil uji HTTP nyata ke `http://127.0.0.1:8000` (server uvicorn):

```text
=== GET /matkul ===
HTTP 200
[{"kode":"IF25-22014","nama":"Pengembangan Aplikasi Web","sks":3,"id":1}, ...]

=== GET /matkul?sks=3 ===
HTTP 200
[... 5 mata kuliah ber-SKS 3 ...]

=== GET /matkul/IF25-22014 ===
HTTP 200
{"kode":"IF25-22014","nama":"Pengembangan Aplikasi Web","sks":3,"id":1}

=== GET /matkul/IF25-99999 (harus 404) ===
HTTP 404
{"detail":"Mata kuliah tidak ditemukan"}

=== POST /matkul (baru, harus 201) ===
HTTP 201
{"kode":"IF25-21031","nama":"Pemrograman Jaringan","sks":3,"id":8}

=== POST /matkul (duplikat, harus 409) ===
HTTP 409
{"detail":"Mata kuliah IF25-21031 sudah ada"}

=== POST /matkul (tidak valid, harus 422) ===
HTTP 422
{"detail":[{"type":"string_pattern_mismatch","loc":["body","kode"], ...},
{"type":"less_than_equal","loc":["body","sks"], ...}]}
```

Alasan: pengecekan kode duplikat dilakukan sebelum `commit`, dan `IntegrityError`
juga ditangkap agar dua permintaan bersamaan tetap dibalas 409, bukan 500.

![Swagger API KRS](docs/p12/10_swagger_p12.png)

### 3.2 Bukti permanen

Mata kuliah `IF25-21031` ditambahkan lewat endpoint POST (endpoint yang sama
dengan tombol *Try it out* pada `/docs`). Server dimatikan, dinyalakan ulang,
lalu data diambil lagi:

```text
Server PID 29508 dimatikan. Cek port:
Server baru PID 23104. GET /matkul/IF25-21031:
HTTP 200
{"kode":"IF25-21031","nama":"Pemrograman Jaringan","sks":3,"id":8}
Langsung dari PostgreSQL:
 id |    kode    |         nama         | sks
----+------------+----------------------+-----
  8 | IF25-21031 | Pemrograman Jaringan |   3
(1 row)
```

Halaman Next.js P11 dijalankan tanpa perubahan kode dan membaca API P12 yang
sekarang memakai PostgreSQL:

![Halaman P11 membaca PostgreSQL](docs/p12/p11_nextjs_3000.png)

Alasan: data tetap ada setelah restart karena tersimpan di PostgreSQL, bukan di
list Python yang hilang saat proses berhenti.

---

## Bagian 4 - Pengayaan, Migrasi

Kolom `deskripsi` ditambahkan ke model `Matkul`, lalu migrasi dibuat dengan
`alembic revision --autogenerate` dan diterapkan dengan `alembic upgrade head`.

Isi berkas migrasi yang dihasilkan
(`alembic/versions/00a3d5b9d176_tambah_kolom_deskripsi_ke_tabel_matkul.py`):

```python
"""tambah kolom deskripsi ke tabel matkul

Revision ID: 00a3d5b9d176
Revises:
Create Date: 2026-12-09 22:36:47.059264

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '00a3d5b9d176'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('matkul', sa.Column('deskripsi', sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column('matkul', 'deskripsi')
```

Keluaran `alembic upgrade head` dan struktur tabel:

```text
INFO  [alembic.runtime.migration] Running upgrade  -> 00a3d5b9d176, tambah kolom deskripsi ke tabel matkul

  Column   |         Type          | Nullable |              Default
-----------+-----------------------+----------+-----------------------------------
 id        | integer               | not null | nextval('matkul_id_seq'::regclass)
 kode      | character varying(12) | not null |
 nama      | text                  | not null |
 sks       | integer               | not null |
 deskripsi | text                  |          |

 version_num
--------------
 00a3d5b9d176
(1 row)
```

Uji API sesudah migrasi:

```text
=== GET sebelum isi deskripsi ===
HTTP 200
{"kode":"IF25-21031","nama":"Pemrograman Jaringan","sks":3,"deskripsi":null,"id":8}

=== POST dengan deskripsi ===
HTTP 201
{"kode":"IF25-21032","nama":"Sistem Operasi","sks":3,
 "deskripsi":"Mata kuliah tentang proses, memori, dan penjadwalan.","id":9}

=== PUT mengisi deskripsi ===
HTTP 200
{"kode":"IF25-21031","nama":"Pemrograman Jaringan","sks":3,
 "deskripsi":"Socket, TCP/IP, dan pemrograman klien-server.","id":8}
```

Alasan: perubahan struktur tabel dicatat sebagai migrasi agar bisa diterapkan
ulang di komputer lain tanpa mengubah data yang sudah ada.

---

## Integrasi website UTS

Repo UTS: <https://github.com/nblable/uts-paw>, commit
[`e62e733`](https://github.com/nblable/uts-paw/commit/e62e733).

Perubahan utama:

- `localStorage` dan `app/public/data/koleksi.json` dihapus.
- `KoleksiProvider` memakai `fetch` ke API: `GET /items`, `GET /kategori`,
  `POST /items`, `PUT /items/{id}`, `DELETE /items/{id}`.
- Halaman `Ubah` ditambahkan; formulir `Tambah` dan `Ubah` memakai komponen yang
  sama dan menampilkan galat 422 per kolom.
- Backend `api/` memakai SQLAlchemy, Alembic, dan basis data `uts_123140062`.

Hasil uji backend:

```text
=== GET /items (awal, 10 item) ===
HTTP 200
[... 10 agenda ...]

=== POST /items (201) ===
HTTP 201
{"judul":"Uji Integrasi Database","kategori_id":8,"tanggal":"2026-12-20",
 "lokasi":"Lab Komputer","penyelenggara":"Nabila Ramadhani Mujahidin",
 "id":11,"kategori":"Seminar"}

=== PUT /items/11 (200) ===
HTTP 200
{"judul":"Uji Integrasi Database (diubah)", ...}

Jumlah item sesudah POST: 11
=== DELETE /items/11 (204) ===
HTTP 204

Jumlah item sesudah DELETE: 10
=== POST tidak valid (422) ===
HTTP 422
[... galat validasi judul, lokasi, penyelenggara ...]
=== PUT id tidak ada (404) ===
HTTP 404
{"detail":"Item tidak ditemukan"}
```

Hasil tes otomatis:

- `app`: `npm test` -> **8 passed**, `npm run build` sukses.
- `api`: `pytest` -> **7 passed**.

Bukti tampilan:

| Halaman | Tangkapan layar |
|---|---|
| Beranda | ![Beranda](docs/p12/uts/uts_beranda.png) |
| Koleksi | ![Koleksi](docs/p12/uts/uts_koleksi.png) |
| Detail | ![Detail](docs/p12/uts/uts_detail.png) |
| Statistik | ![Statistik](docs/p12/uts/uts_statistik.png) |
| Tambah | ![Tambah](docs/p12/uts/uts_tambah.png) |
| Swagger | ![Swagger UTS](docs/p12/uts/uts_swagger.png) |

Alasan: seluruh data agenda kini berasal dari PostgreSQL, sehingga perubahan
tetap ada setelah browser ditutup dan bisa dipakai bersama oleh beberapa klien.

---

## Kendala yang ditemukan

1. PostgreSQL 16 yang sudah ada tidak diketahui password-nya, sehingga dipakai
   instalasi baru PostgreSQL 19 pada port 5433.
2. Port 8000 masih dipakai server P11 lama; proses lama dihentikan sebelum uji
   P12.
3. Halaman P11 dibuka dari `127.0.0.1:3000` sehingga CORS perlu menambahkan
   origin `http://127.0.0.1:3000` selain `http://localhost:3000`.
4. Pemeriksaan berpasangan tidak dapat dilakukan karena dikerjakan mandiri;
   sebagai gantinya setiap langkah diverifikasi lewat psql, uji HTTP, dan tes
   otomatis.

## Cara menjalankan

```powershell
# 1. basis data
psql -U postgres -p 5433 -c "CREATE DATABASE krs_123140062;"
psql -U postgres -p 5433 -d krs_123140062 -f schema.sql
psql -U postgres -p 5433 -d krs_123140062 -f seed.sql
psql -U postgres -p 5433 -d krs_123140062 -f query.sql

# 2. API P12
cd "02 Hands-on/P12 - PostgreSQL - Hands-on/starter"
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # isi password PostgreSQL
alembic upgrade head
uvicorn app.main:app --port 8000

# 3. website UTS
cd <repo-uts-paw>\api
pip install -r requirements.txt
alembic upgrade head
psql -U postgres -p 5433 -d uts_123140062 -f seed.sql
uvicorn app.main:app --port 8001

cd ..\app
npm install
npm run dev
```

## Daftar commit

| Commit | Pesan |
|---|---|
| [`eead549`](https://github.com/nblable/123140062_Praktikum_PAW/commit/eead549) | `feat(p12): create PostgreSQL database and SQL queries` |
| [`d716832`](https://github.com/nblable/123140062_Praktikum_PAW/commit/d716832) | `feat(p12): connect FastAPI to PostgreSQL with SQLAlchemy` |
| [`858bb92`](https://github.com/nblable/123140062_Praktikum_PAW/commit/858bb92) | `feat(p12): add deskripsi column with Alembic migration` |
| [`b970423`](https://github.com/nblable/123140062_Praktikum_PAW/commit/b970423) | `feat(p12): integrate UTS website with PostgreSQL API` |
| [`e62e733`](https://github.com/nblable/uts-paw/commit/e62e733) | `feat(p12): hubungkan website UTS ke PostgreSQL melalui API` |

Semua keluaran di laporan ini berasal dari eksekusi nyata pada 9 Desember 2026.
Berkas `.env` berisi password dan tidak di-commit.
