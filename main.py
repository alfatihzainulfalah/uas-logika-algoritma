"""Sistem Informasi Perpustakaan: Katalog, Sirkulasi & Analisis (Studi Kasus 4)."""

from __future__ import annotations

import json
import sys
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


def jalankan_cli() -> None:
    """Menjalankan antarmuka menu berbasis terminal."""
    katalog, pinjaman = muat_data()

    while True:
        print("\n=== SISTEM INFORMASI PERPUSTAKAAN ===")
        print("1. Cari buku")
        print("2. Pinjam buku")
        print("3. Kembalikan buku")
        print("4. Laporan koleksi")
        print("5. Keluar")
        pilihan = input("Pilih menu (1-5): ").strip()

        if pilihan == "1":
            kunci = input("Masukkan kata kunci judul: ")
            hasil = cari_buku(katalog, kunci)
            if not hasil:
                print("Tidak ada buku yang cocok.")
            else:
                for judul, (penulis, tahun, stok, kategori) in hasil:
                    print(f"- {judul} | {penulis} ({tahun}) | Stok: {stok} | {kategori}")
        elif pilihan == "2":
            judul = input("Judul buku yang dipinjam: ").strip()
            _, pesan = pinjam_buku(katalog, pinjaman, judul)
            print(pesan)
            simpan_data(katalog, pinjaman)
        elif pilihan == "3":
            judul = input("Judul buku yang dikembalikan: ").strip()
            _, pesan = kembalikan_buku(katalog, pinjaman, judul)
            print(pesan)
            simpan_data(katalog, pinjaman)
        elif pilihan == "4":
            lap = laporan_koleksi(katalog)
            tertua = cari_tertua(katalog)
            print("\n--- LAPORAN KOLEKSI ---")
            print(f"Total judul      : {lap['total_judul']}")
            print(f"Total stok       : {lap['total_stok']}")
            print(f"Stok <= 2        : {lap['stok_kritis']}")
            print(f"Frekuensi kat.   : {lap['frekuensi_kategori']}")
            print(f"Kategori terbanyak: {lap['kategori_terbanyak']}")
            print(f"Rata-rata tahun  : {lap['rata_rata_tahun']}")
            if tertua:
                print(f"Buku tertua      : {tertua[0]} ({tertua[2]})")
        elif pilihan == "5":
            simpan_data(katalog, pinjaman)
            print("Data tersimpan. Sampai jumpa!")
            break
        else:
            print("Input menu tidak valid. Silakan coba lagi.")
            continue


def jalankan_gui() -> None:
    """Antarmuka grafis opsional menggunakan tkinter."""
    import tkinter as tk
    from tkinter import messagebox, ttk

    katalog, pinjaman = muat_data()
    root = tk.Tk()
    root.title("SIPUS — Sistem Informasi Perpustakaan")
    root.geometry("820x520")

    frame_top = ttk.Frame(root, padding=10)
    frame_top.pack(fill="x")

    ttk.Label(frame_top, text="Cari Judul:").pack(side="left")
    entry_cari = ttk.Entry(frame_top, width=32)
    entry_cari.pack(side="left", padx=6)

    kolom = ("judul", "penulis", "tahun", "stok", "kategori", "dipinjam")
    tree = ttk.Treeview(root, columns=kolom, show="headings", height=14)
    for col, text, w in [
        ("judul", "Judul", 250),
        ("penulis", "Penulis", 160),
        ("tahun", "Tahun", 70),
        ("stok", "Stok", 60),
        ("kategori", "Kategori", 120),
        ("dipinjam", "Dipinjam", 80),
    ]:
        tree.heading(col, text=text)
        tree.column(col, width=w, anchor="center" if col in ("tahun", "stok", "dipinjam") else "w")
    tree.pack(fill="both", expand=True, padx=10)

    lbl_status = ttk.Label(root, text="Siap.", padding=8)
    lbl_status.pack(fill="x")

    def refresh_table(data: KatalogType) -> None:
        tree.delete(*tree.get_children())
        for judul, (penulis, tahun, stok, kategori) in data.items():
            tree.insert("", "end", values=(judul, penulis, tahun, stok, kategori, pinjaman.get(judul, 0)))

    def aksi_cari() -> None:
        hasil = cari_buku(katalog, entry_cari.get())
        refresh_table({judul: info for judul, info in hasil})
        lbl_status.config(text=f"Ditemukan {len(hasil)} buku.")

    def ambil_judul_terpilih() -> str | None:
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Info", "Pilih salah satu baris buku terlebih dahulu.")
            return None
        return str(tree.item(sel[0], "values")[0])

    def aksi_pinjam() -> None:
        judul = ambil_judul_terpilih()
        if not judul:
            return
        ok, msg = pinjam_buku(katalog, pinjaman, judul)
        simpan_data(katalog, pinjaman)
        refresh_table(katalog)
        lbl_status.config(text=msg)
        (messagebox.showinfo if ok else messagebox.showwarning)("Sirkulasi", msg)

    def aksi_kembali() -> None:
        judul = ambil_judul_terpilih()
        if not judul:
            return
        ok, msg = kembalikan_buku(katalog, pinjaman, judul)
        simpan_data(katalog, pinjaman)
        refresh_table(katalog)
        lbl_status.config(text=msg)
        (messagebox.showinfo if ok else messagebox.showwarning)("Sirkulasi", msg)

    def aksi_laporan() -> None:
        lap = laporan_koleksi(katalog)
        tertua = cari_tertua(katalog)
        teks = (
            f"Total Judul: {lap['total_judul']}\n"
            f"Total Stok: {lap['total_stok']}\n"
            f"Stok <= 2: {lap['stok_kritis']}\n"
            f"Frekuensi Kategori: {lap['frekuensi_kategori']}\n"
            f"Kategori Terbanyak: {lap['kategori_terbanyak']}\n"
            f"Rata-rata Tahun: {lap['rata_rata_tahun']}\n"
            f"Buku Tertua (D&C): {tertua[0]} ({tertua[2]})" if tertua else "Katalog kosong."
        )
        messagebox.showinfo("Laporan Koleksi", teks)

    frame_btn = ttk.Frame(root, padding=10)
    frame_btn.pack(fill="x")
    ttk.Button(frame_btn, text="Cari", command=aksi_cari).pack(side="left", padx=4)
    ttk.Button(frame_btn, text="Reset", command=lambda: refresh_table(katalog)).pack(side="left", padx=4)
    ttk.Button(frame_btn, text="Pinjam", command=aksi_pinjam).pack(side="left", padx=4)
    ttk.Button(frame_btn, text="Kembalikan", command=aksi_kembali).pack(side="left", padx=4)
    ttk.Button(frame_btn, text="Laporan", command=aksi_laporan).pack(side="left", padx=4)

    refresh_table(katalog)
    root.mainloop()


if __name__ == "__main__":
    if "--cli" in sys.argv:
        jalankan_cli()
    else:
        jalankan_gui()
