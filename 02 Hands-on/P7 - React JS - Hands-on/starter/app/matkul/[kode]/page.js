"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ambilMatkulSatu } from "../../../lib/api";

export default function DetailMatkul() {
  const { kode } = useParams();
  const [matkul, setMatkul] = useState(null);
  const [memuat, setMemuat] = useState(true);
  const [galat, setGalat] = useState("");

  useEffect(() => {
    let aktif = true;
    setMemuat(true);
    setGalat("");
    ambilMatkulSatu(kode)
      .then((data) => {
        if (aktif) setMatkul(data);
      })
      .catch((e) => {
        if (aktif) setGalat(e.message);
      })
      .finally(() => {
        if (aktif) setMemuat(false);
      });
    return () => {
      aktif = false;
    };
  }, [kode]);

  return (
    <main>
      <p>
        <Link href="/">&larr; Kembali ke daftar</Link>
      </p>
      <h1>Detail Mata Kuliah</h1>

      {memuat && <p>Memuat data dari API...</p>}
      {galat && <p role="alert">{galat}</p>}

      {matkul && (
        <table>
          <tbody>
            <tr>
              <th align="left">Kode</th>
              <td>{matkul.kode}</td>
            </tr>
            <tr>
              <th align="left">Nama</th>
              <td>{matkul.nama}</td>
            </tr>
            <tr>
              <th align="left">SKS</th>
              <td>{matkul.sks}</td>
            </tr>
          </tbody>
        </table>
      )}
    </main>
  );
}
