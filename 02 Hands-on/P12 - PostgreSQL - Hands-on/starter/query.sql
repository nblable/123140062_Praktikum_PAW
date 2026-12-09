-- Semua query P12, dijalankan dari folder starter.
-- Urutan:
--   psql -U postgres -c "CREATE DATABASE krs_123140062;"
--   psql -U postgres -d krs_123140062 -f schema.sql
--   psql -U postgres -d krs_123140062 -f seed.sql
--   psql -U postgres -d krs_123140062 -f query.sql
--
-- NIM 123140062: A = 2 (digit terakhir), B = 6 (digit kedua dari belakang).
-- Soal 1.1 memakai 3 + (A mod 3) = 5 mata kuliah.
-- Soal 2.2 memakai batas total SKS > 6 + B = 12.

-- ============================================================
-- 1.1 Data diri dan 5 mata kuliah semester 3
-- ============================================================
INSERT INTO mahasiswa (nim, nama)
VALUES ('123140062', 'Nabila Ramadhani Mujahidin')
ON CONFLICT (nim) DO NOTHING;

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT mh.id, mk.id, 3
FROM mahasiswa mh
JOIN matkul mk
  ON mk.kode IN (
    'IF25-22014',
    'IF25-22017',
    'IF25-21012',
    'IF25-21020',
    'IF25-21099'
  )
WHERE mh.nim = '123140062'
ON CONFLICT (mahasiswa_id, matkul_id, semester) DO NOTHING;

SELECT mh.nim, mh.nama, mk.kode, mk.nama, k.semester
FROM krs k
JOIN mahasiswa mh ON mh.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
WHERE mh.nim = '123140062' AND k.semester = 3
ORDER BY mk.nama;

-- ============================================================
-- 1.2 Mata kuliah SKS 3 urut nama, lalu UPDATE satu mata kuliah pilihan
-- ============================================================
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

-- ============================================================
-- 2.1 KRS lengkap semester 3 dengan JOIN tiga tabel
-- ============================================================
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

-- ============================================================
-- 2.2 Total SKS per mahasiswa, hanya yang totalnya di atas 12
-- ============================================================
SELECT mh.nim,
       mh.nama AS mahasiswa,
       SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa mh ON mh.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
GROUP BY mh.id, mh.nim, mh.nama
HAVING SUM(mk.sks) > 12
ORDER BY total_sks DESC, mh.nim;
