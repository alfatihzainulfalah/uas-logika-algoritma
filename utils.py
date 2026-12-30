"""Tipe data, penyimpanan, dan logika perpustakaan."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

# Tipe data: {judul: (penulis, tahun, stok, kategori)}
KatalogType = Dict[str, Tuple[str, int, int, str]]
PinjamanType = Dict[str, int]

DATA_FILE = Path(__file__).with_name("perpustakaan_data.json")

KATALOG_AWAL: KatalogType = {
    "Pengantar Algoritma": ("Cormen", 2009, 4, "Informatika"),
    "Struktur Data Python": ("Budi Santoso", 2021, 2, "Informatika"),
    "Basis Data Relasional": ("Ramez Elmasri", 2016, 1, "Basis Data"),
    "Sejarah Nusantara": ("Sartono Kartodirdjo", 1992, 5, "Sejarah"),
    "Pemrograman Web Modern": ("Rina Wijaya", 2023, 0, "Web"),
}


def muat_data(filepath: Path = DATA_FILE) -> Tuple[KatalogType, PinjamanType]:
    """Memuat katalog dan data pinjaman dari JSON; jika belum ada, pakai data awal."""
    if not filepath.exists():
        return dict(KATALOG_AWAL), {}

    try:
        raw = json.loads(filepath.read_text(encoding="utf-8"))
        katalog: KatalogType = {}
        for judul, info in raw.get("katalog", {}).items():
            penulis, tahun, stok, kategori = info
            katalog[str(judul)] = (str(penulis), int(tahun), int(stok), str(kategori))
        pinjaman: PinjamanType = {
            str(judul): int(jml) for judul, jml in raw.get("pinjaman", {}).items()
        }
        return katalog, pinjaman
    except (OSError, ValueError, TypeError, KeyError):
        # Fallback aman jika file JSON rusak/tidak valid
        return dict(KATALOG_AWAL), {}


def simpan_data(
    katalog: KatalogType, pinjaman: PinjamanType, filepath: Path = DATA_FILE
) -> None:
    """Menyimpan katalog dan status sirkulasi ke file JSON."""
    payload = {
        "katalog": {judul: list(info) for judul, info in katalog.items()},
        "pinjaman": pinjaman,
    }
    filepath.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def cari_buku(katalog: KatalogType, kata_kunci: str) -> List[Tuple[str, Tuple[str, int, int, str]]]:
    """Mencari buku berdasarkan kata kunci judul secara case-insensitive (Linear Search)."""
    kunci = kata_kunci.strip().lower()
    if not kunci or not katalog:
        return []

    hasil: List[Tuple[str, Tuple[str, int, int, str]]] = []
    # Linear Search manual agar sesuai ketentuan pemetaan materi
    for judul, info in katalog.items():
        if kunci in judul.lower():
            hasil.append((judul, info))
    return hasil


def _cari_tertua_dnc(
    items: List[Tuple[str, str, int, int, str]], kiri: int, kanan: int
) -> Tuple[str, str, int, int, str]:
    """Helper rekursif Divide and Conquer untuk mencari buku dengan tahun terbit terkecil."""
    if kiri == kanan:
        return items[kiri]

    tengah = (kiri + kanan) // 2
    kandidat_kiri = _cari_tertua_dnc(items, kiri, tengah)
    kandidat_kanan = _cari_tertua_dnc(items, tengah + 1, kanan)

    # Bandingkan tahun terbit (indeks ke-2)
    return kandidat_kiri if kandidat_kiri[2] <= kandidat_kanan[2] else kandidat_kanan


def cari_tertua(katalog: KatalogType) -> Tuple[str, str, int, int, str] | None:
    """Mengembalikan data buku tertua menggunakan pendekatan Divide and Conquer."""
    if not katalog:
        return None

    items = [
        (judul, info[0], info[1], info[2], info[3]) for judul, info in katalog.items()
    ]
    return _cari_tertua_dnc(items, 0, len(items) - 1)


def pinjam_buku(katalog: KatalogType, pinjaman: PinjamanType, judul: str) -> Tuple[bool, str]:
    """Memproses peminjaman buku dengan validasi keberadaan dan stok."""
    if judul not in katalog:
        return False, f"Buku '{judul}' tidak ditemukan di katalog."

    penulis, tahun, stok, kategori = katalog[judul]
    if stok <= 0:
        return False, f"Gagal meminjam '{judul}': stok sedang kosong (0)."

    katalog[judul] = (penulis, tahun, stok - 1, kategori)
    pinjaman[judul] = pinjaman.get(judul, 0) + 1
    return True, f"Berhasil meminjam '{judul}'. Sisa stok: {stok - 1}."


def kembalikan_buku(
    katalog: KatalogType, pinjaman: PinjamanType, judul: str
) -> Tuple[bool, str]:
    """Memproses pengembalian buku dengan validasi status peminjaman."""
    if judul not in katalog:
        return False, f"Buku '{judul}' tidak terdaftar di katalog."

    sedang_dipinjam = pinjaman.get(judul, 0)
    if sedang_dipinjam <= 0:
        return False, f"Buku '{judul}' tidak sedang dipinjam."

    penulis, tahun, stok, kategori = katalog[judul]
    katalog[judul] = (penulis, tahun, stok + 1, kategori)
    pinjaman[judul] = sedang_dipinjam - 1
    return True, f"Berhasil mengembalikan '{judul}'. Stok sekarang: {stok + 1}."


def laporan_koleksi(katalog: KatalogType) -> Dict[str, object]:
    """Menghasilkan ringkasan statistik katalog dan frekuensi kategori."""
    if not katalog:
        return {
            "total_judul": 0,
            "total_stok": 0,
            "stok_kritis": [],
            "frekuensi_kategori": {},
            "kategori_terbanyak": None,
            "rata_rata_tahun": 0.0,
        }

    total_judul = 0
    total_stok = 0
    total_tahun = 0
    stok_kritis: List[Tuple[str, int]] = []
    frekuensi_kategori: Dict[str, int] = {}

    for judul, (_, tahun, stok, kategori) in katalog.items():
        total_judul += 1
        total_stok += stok
        total_tahun += tahun

        if stok <= 2:
            stok_kritis.append((judul, stok))

        frekuensi_kategori[kategori] = frekuensi_kategori.get(kategori, 0) + 1

    kategori_terbanyak = None
    max_jumlah = -1
    for kategori, jumlah in frekuensi_kategori.items():
        if jumlah > max_jumlah:
            max_jumlah = jumlah
            kategori_terbanyak = kategori

    return {
        "total_judul": total_judul,
        "total_stok": total_stok,
        "stok_kritis": stok_kritis,
        "frekuensi_kategori": frekuensi_kategori,
        "kategori_terbanyak": (kategori_terbanyak, max_jumlah),
        "rata_rata_tahun": round(total_tahun / total_judul, 2),
    }


# --- Data peminjam & riwayat transaksi ---
# Disimpan terpisah agar format perpustakaan_data.json (dipakai mode CLI) tidak berubah.
ANGGOTA_FILE = Path(__file__).with_name("peminjam_data.json")

# Transaksi: {"nama": ..., "judul": ..., "tgl_pinjam": ..., "tgl_kembali": ... atau None}
TransaksiType = Dict[str, str | None]


def muat_anggota(filepath: Path = ANGGOTA_FILE) -> Tuple[List[str], List[TransaksiType]]:
    """Memuat daftar peminjam dan riwayat transaksi; kosong jika belum ada/rusak."""
    try:
        raw = json.loads(filepath.read_text(encoding="utf-8"))
        return list(raw.get("peminjam", [])), list(raw.get("transaksi", []))
    except (OSError, ValueError, TypeError, AttributeError):
        return [], []


def simpan_anggota(
    peminjam: List[str], transaksi: List[TransaksiType], filepath: Path = ANGGOTA_FILE
) -> None:
    """Menyimpan daftar peminjam dan riwayat transaksi ke file JSON."""
    payload = {"peminjam": peminjam, "transaksi": transaksi}
    filepath.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def tambah_peminjam(peminjam: List[str], nama: str) -> Tuple[bool, str]:
    """Menambahkan peminjam baru; nama tidak boleh kosong atau ganda."""
    nama = nama.strip()
    if not nama:
        return False, "Nama peminjam tidak boleh kosong."
    if nama.lower() in (p.lower() for p in peminjam):
        return False, f"Peminjam '{nama}' sudah terdaftar."
    peminjam.append(nama)
    return True, f"Peminjam '{nama}' ditambahkan."


def sinkron_transaksi(transaksi: List[TransaksiType], pinjaman: PinjamanType) -> None:
    """Menutup transaksi yang bukunya sudah dikembalikan lewat mode CLI (tertua dulu)."""
    aktif: Dict[str, List[TransaksiType]] = {}
    for data in transaksi:
        if data["tgl_kembali"] is None:
            aktif.setdefault(str(data["judul"]), []).append(data)

    for judul, daftar in aktif.items():
        lebih = len(daftar) - pinjaman.get(judul, 0)
        for data in daftar[: max(lebih, 0)]:
            data["tgl_kembali"] = "via CLI"
