"""Menambah satu mata kuliah untuk menguji commit dan persistensi.

Contoh:
    python tambah_matkul.py
    python tambah_matkul.py            # dijalankan lagi, tidak membuat duplikat
    python tambah_matkul.py --tanpa-commit
"""

import sys

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Matkul

KODE = "IF25-21030"
NAMA = "Kecerdasan Buatan"
SKS = 3


def main() -> None:
    tanpa_commit = "--tanpa-commit" in sys.argv

    with SessionLocal() as db:
        sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == KODE))
        if sudah_ada:
            print(f"{KODE} sudah ada di database, tidak menambah duplikat.")
            return

        baru = Matkul(kode=KODE, nama=NAMA, sks=SKS)
        db.add(baru)
        db.flush()
        print(f"Ditambahkan ke session: {baru.kode} - {baru.nama} (id sementara {baru.id})")

        if tanpa_commit:
            print("db.commit() SENGAJA dilewati; session akan ditutup tanpa menyimpan.")
        else:
            db.commit()
            db.refresh(baru)
            print(f"Commit berhasil. Data tersimpan permanen dengan id {baru.id}.")


if __name__ == "__main__":
    main()
