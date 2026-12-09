"""Pengujian API KRS P11 memakai TestClient (tanpa server terpisah)."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main  # noqa: E402

client = TestClient(main.app)

DATA_AWAL = [dict(item) for item in main.DATA]


@pytest.fixture(autouse=True)
def reset_data():
    """Kembalikan DATA ke kondisi starter sebelum dan sesudah tiap test."""
    main.DATA[:] = [dict(item) for item in DATA_AWAL]
    yield
    main.DATA[:] = [dict(item) for item in DATA_AWAL]


def test_beranda():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json() == {"pesan": "API KRS berjalan"}


def test_daftar_matkul_bawaan():
    res = client.get("/matkul")
    assert res.status_code == 200
    assert len(res.json()) == len(DATA_AWAL)


def test_daftar_matkul_disaring_sks():
    res = client.get("/matkul", params={"sks": 3})
    assert res.status_code == 200
    assert len(res.json()) == 3
    assert all(m["sks"] == 3 for m in res.json())

    res = client.get("/matkul", params={"sks": 7})
    assert res.status_code == 200
    assert res.json() == []


def test_sks_bukan_angka_422():
    res = client.get("/matkul", params={"sks": "tiga"})
    assert res.status_code == 422
    detail = res.json()["detail"][0]
    assert detail["loc"] == ["query", "sks"]
    assert "valid integer" in detail["msg"]


def test_detail_matkul_ditemukan():
    res = client.get("/matkul/IF25-21099")
    assert res.status_code == 200
    assert res.json() == {
        "kode": "IF25-21099",
        "nama": "Kerja Praktik",
        "sks": 2,
    }


def test_detail_matkul_tidak_ditemukan():
    res = client.get("/matkul/IF00-00000")
    assert res.status_code == 404
    assert res.json()["detail"] == "Mata kuliah tidak ditemukan"


def test_halo_nama():
    res = client.get("/halo/Naufal")
    assert res.status_code == 200
    assert res.json() == {"pesan": "Halo, Naufal"}


def test_tambah_matkul_201():
    baru = {"kode": "IF25-21020", "nama": "Jaringan Komputer", "sks": 3}
    res = client.post("/matkul", json=baru)
    assert res.status_code == 201
    assert res.json() == baru
    assert len(main.DATA) == len(DATA_AWAL) + 1
    assert client.get("/matkul/IF25-21020").json() == baru


def test_tambah_matkul_duplikat_409():
    res = client.post(
        "/matkul",
        json={"kode": "IF25-22014", "nama": "Duplikat", "sks": 3},
    )
    assert res.status_code == 409
    assert "sudah ada" in res.json()["detail"]
    assert len(main.DATA) == len(DATA_AWAL)


@pytest.mark.parametrize(
    ("body", "kolom", "potongan_pesan"),
    [
        (
            {"kode": "IF25-2201", "nama": "Kode Salah", "sks": 3},
            "kode",
            "String should match pattern",
        ),
        (
            {"kode": "IF25-21021", "nama": "AB", "sks": 3},
            "nama",
            "at least 3 characters",
        ),
        (
            {"kode": "IF25-21022", "nama": "SKS Nol", "sks": 0},
            "sks",
            "greater than or equal to 1",
        ),
        (
            {"kode": "IF25-21023", "nama": "SKS Sembilan", "sks": 9},
            "sks",
            "less than or equal to 6",
        ),
    ],
)
def test_validasi_body_422(body, kolom, potongan_pesan):
    res = client.post("/matkul", json=body)
    assert res.status_code == 422
    detail = res.json()["detail"][0]
    assert detail["loc"] == ["body", kolom]
    assert potongan_pesan in detail["msg"]
    assert len(main.DATA) == len(DATA_AWAL)


def test_ubah_matkul_200():
    baru = {"kode": "IF25-21099", "nama": "Kerja Praktik Lanjut", "sks": 4}
    res = client.put("/matkul/IF25-21099", json=baru)
    assert res.status_code == 200
    assert res.json() == baru
    assert client.get("/matkul/IF25-21099").json() == baru


def test_ubah_matkul_tidak_ditemukan_404():
    res = client.put(
        "/matkul/IF00-00000",
        json={"kode": "IF00-00000", "nama": "Tidak Ada", "sks": 3},
    )
    assert res.status_code == 404
    assert res.json()["detail"] == "Mata kuliah tidak ditemukan"


def test_ubah_matkul_kode_bentrok_409():
    res = client.put(
        "/matkul/IF25-21099",
        json={"kode": "IF25-22014", "nama": "Bentrok", "sks": 3},
    )
    assert res.status_code == 409
    assert "sudah ada" in res.json()["detail"]


def test_hapus_matkul_204():
    res = client.delete("/matkul/IF25-21099")
    assert res.status_code == 204
    assert res.content == b""
    assert len(main.DATA) == len(DATA_AWAL) - 1
    assert client.get("/matkul/IF25-21099").status_code == 404


def test_hapus_matkul_tidak_ditemukan_404():
    res = client.delete("/matkul/IF00-00000")
    assert res.status_code == 404
    assert res.json()["detail"] == "Mata kuliah tidak ditemukan"
