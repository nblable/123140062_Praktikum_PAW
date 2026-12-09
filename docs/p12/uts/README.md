# Bukti Integrasi Website UTS dengan PostgreSQL

Repo website UTS: <https://github.com/nblable/uts-paw>

Commit integrasi: `e62e733` — `feat(p12): hubungkan website UTS ke PostgreSQL melalui API`

## Yang diubah

- Penyimpanan `localStorage` dan berkas `app/public/data/koleksi.json` dihapus.
- `KoleksiProvider` mengambil data dari API (`GET /items`, `GET /kategori`) dan mengirim perubahan lewat `POST`, `PUT`, `DELETE`.
- Halaman `Tambah` dan `Ubah` memakai satu komponen `FormItem` dengan penanganan galat 422 per kolom.
- Backend baru di `api/`: FastAPI + SQLAlchemy + Alembic, basis data `uts_123140062`.
- Kategori dan item diisi dari `api/seed.sql` (10 kategori, 10 agenda).

## Cara menjalankan

```powershell
# terminal 1 - backend
cd api
.venv\Scripts\Activate.ps1
alembic upgrade head
psql -U postgres -d uts_123140062 -f seed.sql
uvicorn app.main:app --port 8001

# terminal 2 - frontend
cd app
npm install
npm run dev
```

`app/.env.local` berisi `VITE_API_URL=http://127.0.0.1:8001`.

## Bukti

| Berkas | Isi |
|---|---|
| `crud_api.txt` | GET/POST/PUT/DELETE `/items`, 422, dan 404 |
| `uts_beranda.png` | ringkasan 10 agenda dari basis data |
| `uts_koleksi.png` | daftar agenda dari basis data |
| `uts_detail.png` | detail agenda |
| `uts_statistik.png` | rekap per kategori |
| `uts_tambah.png` | formulir dengan kategori dari API |
| `uts_swagger.png` | dokumentasi API UTS |

Hasil tes: `npm test` 8 lulus, `npm run build` sukses, `pytest` 7 lulus.
