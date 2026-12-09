from sqlalchemy import CHAR, CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Mahasiswa(Base):
    __tablename__ = "mahasiswa"

    id: Mapped[int] = mapped_column(primary_key=True)
    nim: Mapped[str] = mapped_column(CHAR(9), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)


class Matkul(Base):
    __tablename__ = "matkul"
    __table_args__ = (
        CheckConstraint("sks BETWEEN 1 AND 6", name="ck_matkul_sks"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)


class Krs(Base):
    __tablename__ = "krs"

    mahasiswa_id: Mapped[int] = mapped_column(
        ForeignKey("mahasiswa.id", ondelete="CASCADE"), primary_key=True
    )
    matkul_id: Mapped[int] = mapped_column(
        ForeignKey("matkul.id"), primary_key=True
    )
    semester: Mapped[int] = mapped_column(primary_key=True)
