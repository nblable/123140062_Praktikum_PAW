"use client";

import { useCallback, useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";
import FormMatkul from "../components/FormMatkul";
import { ambilMatkul, hapusMatkul, simpanMatkul } from "../lib/api";

export default function Beranda() {
  const [daftar, setDaftar] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [galat, setGalat] = useState("");
  const [pesan, setPesan] = useState("");
  const [edit, setEdit] = useState(null);
  const [sks, setSks] = useState("");

  const muat = useCallback(async () => {
    setMemuat(true);
    setGalat("");
    try {
      setDaftar(await ambilMatkul(sks));
    } catch (e) {
      setDaftar([]);
      setGalat(e.message);
    } finally {
      setMemuat(false);
    }
  }, [sks]);

  useEffect(() => {
    muat();
  }, [muat]);

  async function simpan(nilai) {
    await simpanMatkul(nilai, edit ? edit.kode : null);
    setPesan(
      edit
        ? "Mata kuliah berhasil diperbarui."
        : "Mata kuliah berhasil disimpan (201)."
    );
    setEdit(null);
    await muat();
  }

  async function hapus(kode) {
    if (!window.confirm(`Hapus mata kuliah ${kode}?`)) return;
    setGalat("");
    setPesan("");
    try {
      await hapusMatkul(kode);
      setPesan(`Mata kuliah ${kode} berhasil dihapus (204).`);
      if (edit?.kode === kode) setEdit(null);
      await muat();
    } catch (e) {
      setGalat(e.message);
    }
  }

  const total = daftar.reduce((jumlah, m) => jumlah + m.sks, 0);

  return (
    <main>
      <h1>KRS Mata Kuliah</h1>
      <p>
        Total SKS yang ditampilkan: <strong>{total}</strong>
      </p>

      <div>
        <label htmlFor="saring">Saring SKS: </label>
        <select
          id="saring"
          value={sks}
          onChange={(e) => setSks(e.target.value)}
        >
          <option value="">Semua</option>
          {[2, 3, 4, 5, 6].map((n) => (
            <option key={n} value={n}>
              {n} SKS
            </option>
          ))}
        </select>
      </div>

      {pesan && <p role="status">{pesan}</p>}
      {galat && <p role="alert">{galat}</p>}

      <FormMatkul
        key={edit ? edit.kode : "baru"}
        awal={edit}
        onSimpan={simpan}
        onBatal={() => setEdit(null)}
      />

      <h2>Daftar mata kuliah</h2>
      {memuat && <p>Memuat data dari API...</p>}
      {!memuat && !galat && daftar.length === 0 && (
        <p>Tidak ada mata kuliah untuk filter ini.</p>
      )}
      {!memuat &&
        daftar.map((m) => (
          <KartuMatkul
            key={m.kode}
            kode={m.kode}
            nama={m.nama}
            sks={m.sks}
            onUbah={() => setEdit(m)}
            onHapus={() => hapus(m.kode)}
          />
        ))}
    </main>
  );
}
