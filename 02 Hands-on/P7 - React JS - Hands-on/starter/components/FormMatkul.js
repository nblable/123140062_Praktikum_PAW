"use client";

import { useState } from "react";
import { GalatAPI } from "../lib/api";
import gaya from "./form.module.css";

const KOSONG = { kode: "", nama: "", sks: "" };
const KOLOM = ["kode", "nama", "sks"];

export default function FormMatkul({ awal, onSimpan, onBatal }) {
  const [nilai, setNilai] = useState(
    awal
      ? { kode: awal.kode, nama: awal.nama, sks: String(awal.sks) }
      : KOSONG
  );
  const [galatKolom, setGalatKolom] = useState({});
  const [galatUmum, setGalatUmum] = useState("");
  const [mengirim, setMengirim] = useState(false);

  function ubah(e) {
    const { name, value } = e.target;
    setNilai((lama) => ({ ...lama, [name]: value }));
    // Pesan kolom yang sudah diperbaiki langsung dibersihkan.
    setGalatKolom((lama) => {
      if (!lama[name]) return lama;
      const baru = { ...lama };
      delete baru[name];
      return baru;
    });
    setGalatUmum("");
  }

  async function kirim(e) {
    e.preventDefault();
    setMengirim(true);
    setGalatKolom({});
    setGalatUmum("");
    try {
      await onSimpan(nilai);
      if (!awal) setNilai(KOSONG);
    } catch (galat) {
      // Respons 422 FastAPI: detail[].loc menentukan kolom yang salah.
      const perKolom = {};
      if (galat instanceof GalatAPI && Array.isArray(galat.detail)) {
        for (const item of galat.detail) {
          const kolom = item.loc?.[item.loc.length - 1];
          if (KOLOM.includes(kolom) && !perKolom[kolom]) {
            perKolom[kolom] = item.msg;
          }
        }
      }
      setGalatKolom(perKolom);
      setGalatUmum(galat.message || "Gagal menyimpan. Coba lagi.");
    } finally {
      setMengirim(false);
    }
  }

  return (
    <form className={gaya.form} onSubmit={kirim} noValidate>
      <h2>{awal ? `Ubah ${awal.kode}` : "Tambah mata kuliah"}</h2>

      <div className={gaya.baris}>
        <label htmlFor="kode">Kode</label>
        <input
          id="kode"
          name="kode"
          value={nilai.kode}
          onChange={ubah}
          placeholder="IF25-22014"
          aria-invalid={Boolean(galatKolom.kode)}
        />
        {galatKolom.kode && (
          <p role="alert" className={gaya.galat}>
            {galatKolom.kode}
          </p>
        )}
      </div>

      <div className={gaya.baris}>
        <label htmlFor="nama">Nama</label>
        <input
          id="nama"
          name="nama"
          value={nilai.nama}
          onChange={ubah}
          placeholder="Pengembangan Aplikasi Web"
          aria-invalid={Boolean(galatKolom.nama)}
        />
        {galatKolom.nama && (
          <p role="alert" className={gaya.galat}>
            {galatKolom.nama}
          </p>
        )}
      </div>

      <div className={gaya.baris}>
        <label htmlFor="sks">SKS</label>
        <input
          id="sks"
          name="sks"
          type="number"
          value={nilai.sks}
          onChange={ubah}
          placeholder="1 - 6"
          aria-invalid={Boolean(galatKolom.sks)}
        />
        {galatKolom.sks && (
          <p role="alert" className={gaya.galat}>
            {galatKolom.sks}
          </p>
        )}
      </div>

      {galatUmum && (
        <p role="alert" className={gaya.galat}>
          {galatUmum}
        </p>
      )}
      <div className={gaya.aksi}>
        <button type="submit" disabled={mengirim}>
          {mengirim ? "Menyimpan..." : awal ? "Simpan perubahan" : "Tambah"}
        </button>
        {awal && (
          <button type="button" onClick={onBatal}>
            Batal
          </button>
        )}
      </div>
    </form>
  );
}
