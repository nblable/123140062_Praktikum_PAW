// Alamat API FastAPI P11. Bisa diganti lewat NEXT_PUBLIC_API_URL.
export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class GalatAPI extends Error {
  constructor(pesan, detail = [], status = 0) {
    super(pesan);
    this.name = "GalatAPI";
    this.detail = detail;
    this.status = status;
  }
}

async function bacaJson(res) {
  try {
    return await res.json();
  } catch {
    return null;
  }
}

async function kirim(url, opsi) {
  try {
    return await fetch(url, opsi);
  } catch {
    throw new GalatAPI(
      `Tidak bisa terhubung ke ${API}. Pastikan server FastAPI sudah berjalan.`
    );
  }
}

export async function ambilMatkul(sks = "") {
  const query = sks === "" ? "" : `?sks=${encodeURIComponent(sks)}`;
  const res = await kirim(`${API}/matkul${query}`);
  const data = await bacaJson(res);
  if (!res.ok) {
    throw new GalatAPI(
      typeof data?.detail === "string" ? data.detail : "Gagal memuat mata kuliah.",
      Array.isArray(data?.detail) ? data.detail : [],
      res.status
    );
  }
  return data;
}

export async function ambilMatkulSatu(kode) {
  const res = await kirim(`${API}/matkul/${encodeURIComponent(kode)}`);
  const data = await bacaJson(res);
  if (res.status === 404) {
    throw new GalatAPI("Mata kuliah tidak ditemukan.", [], 404);
  }
  if (!res.ok) {
    throw new GalatAPI("Gagal memuat detail mata kuliah.", [], res.status);
  }
  return data;
}

export async function simpanMatkul(nilai, kodeLama = null) {
  const url = kodeLama
    ? `${API}/matkul/${encodeURIComponent(kodeLama)}`
    : `${API}/matkul`;
  const res = await kirim(url, {
    method: kodeLama ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(nilai),
  });
  const data = await bacaJson(res);
  if (!res.ok) {
    throw new GalatAPI(
      Array.isArray(data?.detail)
        ? "Data belum valid."
        : data?.detail ?? "Gagal menyimpan. Coba lagi.",
      Array.isArray(data?.detail) ? data.detail : [],
      res.status
    );
  }
  return data;
}

export async function hapusMatkul(kode) {
  const res = await kirim(`${API}/matkul/${encodeURIComponent(kode)}`, {
    method: "DELETE",
  });
  if (res.status === 204) return;
  const data = await bacaJson(res);
  throw new GalatAPI(
    typeof data?.detail === "string"
      ? data.detail
      : "Gagal menghapus mata kuliah.",
    [],
    res.status
  );
}
