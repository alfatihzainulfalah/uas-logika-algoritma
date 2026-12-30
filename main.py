"""Sistem Informasi Perpustakaan: Katalog, Sirkulasi & Analisis (Studi Kasus 4)."""

from __future__ import annotations

import sys

from utils import (
    cari_buku,
    cari_tertua,
    kembalikan_buku,
    laporan_koleksi,
    muat_data,
    pinjam_buku,
    simpan_data,
)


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


if __name__ == "__main__":
    if "--cli" in sys.argv:
        jalankan_cli()
    else:
        # Diimpor di sini agar mode CLI tidak perlu memuat tkinter
        from gui import jalankan_gui

        jalankan_gui()
