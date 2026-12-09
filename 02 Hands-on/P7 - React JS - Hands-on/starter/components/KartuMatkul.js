import Link from "next/link";
import gaya from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks, onUbah, onHapus }) {
  return (
    <article className={gaya.kartu}>
      <h3>{nama}</h3>
      <p>
        {kode} &middot; {sks} SKS
      </p>
      <div className={gaya.aksi}>
        <Link href={`/matkul/${kode}`}>Lihat detail</Link>
        <button type="button" onClick={onUbah}>
          Ubah
        </button>
        <button type="button" onClick={onHapus}>
          Hapus
        </button>
      </div>
    </article>
  );
}
