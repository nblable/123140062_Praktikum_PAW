from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul
from app.schemas import MatkulIn, MatkulOut

app = FastAPI(title="API KRS dengan PostgreSQL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = Annotated[Session, Depends(get_db)]


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(db: DB, sks: int | None = None, batas: int = 7):
    query = select(Matkul).order_by(Matkul.id)
    if sks is not None:
        query = query.where(Matkul.sks == sks)
    return db.scalars(query.limit(batas)).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: DB):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if matkul is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    return matkul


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


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, m: MatkulIn, db: DB):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if matkul is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

    if m.kode != kode and db.scalar(select(Matkul).where(Matkul.kode == m.kode)):
        raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")

    for nama_field, nilai in m.model_dump().items():
        setattr(matkul, nama_field, nilai)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"Mata kuliah {m.kode} sudah ada")
    db.refresh(matkul)
    return matkul


@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str, db: DB):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if matkul is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

    db.delete(matkul)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
