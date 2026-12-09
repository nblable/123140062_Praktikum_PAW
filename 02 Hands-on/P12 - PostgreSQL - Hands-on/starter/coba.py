"""Mencetak mata kuliah SKS 3 urut nama memakai SQLAlchemy ORM."""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Matkul


def main() -> None:
    with SessionLocal() as db:
        query = (
            select(Matkul)
            .where(Matkul.sks == 3)
            .order_by(Matkul.nama.asc())
        )
        hasil = db.scalars(query).all()

        print(f"Mata kuliah dengan SKS 3: {len(hasil)}")
        for matkul in hasil:
            print(f"{matkul.id:>2} | {matkul.kode} | {matkul.nama} | {matkul.sks} SKS")


if __name__ == "__main__":
    main()
