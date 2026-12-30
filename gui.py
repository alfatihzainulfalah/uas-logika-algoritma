"""Antarmuka grafis (tkinter) untuk Sistem Informasi Perpustakaan."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from utils import (
    cari_buku,
    cari_tertua,
    kembalikan_buku,
    laporan_koleksi,
    muat_anggota,
    muat_data,
    pinjam_buku,
    simpan_anggota,
    simpan_data,
    sinkron_transaksi,
    tambah_peminjam,
)

WARNA_SIDEBAR = "#1f2937"
WARNA_AKTIF = "#2563eb"
WARNA_TEKS = "#f9fafb"
MENU = ("Dashboard", "Buku", "Peminjam", "Peminjaman", "Report")


def buat_tabel(induk: tk.Misc, kolom: list[tuple[str, int]], tinggi: int = 10) -> ttk.Treeview:
    """Membuat Treeview dari daftar (judul kolom, lebar)."""
    nama = [teks for teks, _ in kolom]
    tabel = ttk.Treeview(induk, columns=nama, show="headings", height=tinggi)
    for teks, lebar in kolom:
        tabel.heading(teks, text=teks)
        tabel.column(teks, width=lebar)
    return tabel


def isi_tabel(tabel: ttk.Treeview, baris: list[tuple]) -> None:
    """Mengganti seluruh isi tabel."""
    tabel.delete(*tabel.get_children())
    for nilai in baris:
        tabel.insert("", "end", values=nilai)


def jalankan_gui() -> None:
    """Menjalankan jendela utama dengan sidebar menu."""
    katalog, pinjaman = muat_data()
    peminjam, transaksi = muat_anggota()
    sinkron_transaksi(transaksi, pinjaman)

    root = tk.Tk()
    root.title("SIPUS — Sistem Informasi Perpustakaan")
    root.geometry("980x580")
    root.minsize(760, 480)

    # --- Header dengan tombol burger ---
    header = tk.Frame(root, bg=WARNA_SIDEBAR)
    header.pack(fill="x")
    burger = tk.Button(
        header, text="☰", font=("Segoe UI", 16), bg=WARNA_SIDEBAR, fg=WARNA_TEKS,
        activebackground=WARNA_AKTIF, activeforeground=WARNA_TEKS, bd=0, padx=14,
    )
    burger.pack(side="left")
    tk.Label(
        header, text="SIPUS", font=("Segoe UI", 13, "bold"), bg=WARNA_SIDEBAR, fg=WARNA_TEKS
    ).pack(side="left", padx=8)

    badan = ttk.Frame(root)
    badan.pack(fill="both", expand=True)
    sidebar = tk.Frame(badan, bg=WARNA_SIDEBAR, width=180)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)
    konten = ttk.Frame(badan, padding=16)
    konten.pack(side="left", fill="both", expand=True)
    konten.rowconfigure(0, weight=1)
    konten.columnconfigure(0, weight=1)

    def toggle_sidebar() -> None:
        if sidebar.winfo_manager():
            sidebar.pack_forget()
        else:
            sidebar.pack(side="left", fill="y", before=konten)

    burger.config(command=toggle_sidebar)

    halaman: dict[str, ttk.Frame] = {}
    for nama in MENU:
        frame = ttk.Frame(konten)
        frame.grid(row=0, column=0, sticky="nsew")
        ttk.Label(frame, text=nama, font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        halaman[nama] = frame

    # --- Dashboard ---
    kartu = ttk.Frame(halaman["Dashboard"])
    kartu.pack(fill="x")
    angka: dict[str, ttk.Label] = {}
    for i, label in enumerate(("Total Judul", "Total Stok", "Sedang Dipinjam", "Peminjam")):
        kotak = ttk.LabelFrame(kartu, text=label, padding=12)
        kotak.grid(row=0, column=i, sticky="ew", padx=4)
        kartu.columnconfigure(i, weight=1)
        angka[label] = ttk.Label(kotak, font=("Segoe UI", 22, "bold"))
        angka[label].pack()
    ttk.Label(halaman["Dashboard"], text="Stok menipis (≤ 2)").pack(anchor="w", pady=(16, 4))
    tabel_kritis = buat_tabel(halaman["Dashboard"], [("Judul", 320), ("Stok", 80)])
    tabel_kritis.pack(fill="both", expand=True)

    # --- Buku ---
    bar_cari = ttk.Frame(halaman["Buku"])
    bar_cari.pack(fill="x", pady=(0, 8))
    entry_cari = ttk.Entry(bar_cari, width=32)
    entry_cari.pack(side="left")
    tabel_buku = buat_tabel(
        halaman["Buku"],
        [("Judul", 220), ("Penulis", 150), ("Tahun", 60), ("Stok", 50),
         ("Kategori", 100), ("Dipinjam", 70)],
    )
    tabel_buku.pack(fill="both", expand=True)

    def tampilkan_buku(data: list) -> None:
        isi_tabel(
            tabel_buku,
            [(j, p, t, s, k, pinjaman.get(j, 0)) for j, (p, t, s, k) in data],
        )

    def aksi_cari() -> None:
        tampilkan_buku(cari_buku(katalog, entry_cari.get()))

    def aksi_reset() -> None:
        entry_cari.delete(0, "end")
        tampilkan_buku(list(katalog.items()))

    entry_cari.bind("<Return>", lambda _: aksi_cari())
    ttk.Button(bar_cari, text="Cari", command=aksi_cari).pack(side="left", padx=6)
    ttk.Button(bar_cari, text="Reset", command=aksi_reset).pack(side="left")

    # --- Peminjam ---
    bar_nama = ttk.Frame(halaman["Peminjam"])
    bar_nama.pack(fill="x", pady=(0, 8))
    ttk.Label(bar_nama, text="Nama:").pack(side="left")
    entry_nama = ttk.Entry(bar_nama, width=32)
    entry_nama.pack(side="left", padx=6)
    tabel_peminjam = buat_tabel(
        halaman["Peminjam"], [("Nama", 300), ("Sedang Dipinjam", 130), ("Total Transaksi", 130)]
    )
    tabel_peminjam.pack(fill="both", expand=True)

    def aksi_tambah() -> None:
        ok, pesan = tambah_peminjam(peminjam, entry_nama.get())
        if not ok:
            messagebox.showwarning("Peminjam", pesan)
            return
        entry_nama.delete(0, "end")
        simpan_anggota(peminjam, transaksi)
        segarkan()

    entry_nama.bind("<Return>", lambda _: aksi_tambah())
    ttk.Button(bar_nama, text="Tambah", command=aksi_tambah).pack(side="left")

    # --- Peminjaman ---
    form = ttk.Frame(halaman["Peminjaman"])
    form.pack(fill="x", pady=(0, 8))
    ttk.Label(form, text="Peminjam:").pack(side="left")
    pilih_nama = ttk.Combobox(form, state="readonly", width=20)
    pilih_nama.pack(side="left", padx=(4, 12))
    ttk.Label(form, text="Buku:").pack(side="left")
    pilih_buku = ttk.Combobox(form, state="readonly", width=30)
    pilih_buku.pack(side="left", padx=4)
    tabel_pinjam = buat_tabel(
        halaman["Peminjaman"],
        [("Peminjam", 150), ("Judul", 250), ("Tgl Pinjam", 100), ("Tgl Kembali", 100)],
    )
    # Memetakan baris tabel yang masih dipinjam ke (judul, transaksi atau None)
    baris_aktif: dict[str, tuple] = {}

    def aksi_pinjam() -> None:
        nama, judul = pilih_nama.get(), pilih_buku.get()
        if not nama or not judul:
            messagebox.showwarning("Peminjaman", "Pilih peminjam dan buku terlebih dahulu.")
            return
        ok, pesan = pinjam_buku(katalog, pinjaman, judul)
        if ok:
            transaksi.append({
                "nama": nama, "judul": judul,
                "tgl_pinjam": date.today().isoformat(), "tgl_kembali": None,
            })
            simpan_data(katalog, pinjaman)
            simpan_anggota(peminjam, transaksi)
            segarkan()
        (messagebox.showinfo if ok else messagebox.showwarning)("Sirkulasi", pesan)

    def aksi_kembali() -> None:
        pilihan = tabel_pinjam.selection()
        if not pilihan or pilihan[0] not in baris_aktif:
            messagebox.showwarning("Peminjaman", "Pilih baris yang masih dipinjam.")
            return
        judul, data = baris_aktif[pilihan[0]]
        ok, pesan = kembalikan_buku(katalog, pinjaman, judul)
        if ok:
            if data is not None:
                data["tgl_kembali"] = date.today().isoformat()
            simpan_data(katalog, pinjaman)
            simpan_anggota(peminjam, transaksi)
            segarkan()
        (messagebox.showinfo if ok else messagebox.showwarning)("Sirkulasi", pesan)

    ttk.Button(form, text="Pinjam", command=aksi_pinjam).pack(side="left", padx=8)
    ttk.Button(halaman["Peminjaman"], text="Kembalikan yang dipilih", command=aksi_kembali).pack(
        side="bottom", anchor="w", pady=(8, 0)
    )
    tabel_pinjam.pack(fill="both", expand=True)

    def segarkan_pinjaman() -> None:
        tabel_pinjam.delete(*tabel_pinjam.get_children())
        baris_aktif.clear()
        sisa = dict(pinjaman)
        for data in reversed(transaksi):
            kembali = data["tgl_kembali"]
            iid = tabel_pinjam.insert(
                "", "end",
                values=(data["nama"], data["judul"], data["tgl_pinjam"], kembali or "-"),
            )
            if kembali is None:
                baris_aktif[iid] = (data["judul"], data)
                sisa[data["judul"]] = sisa.get(data["judul"], 0) - 1
        # Pinjaman tanpa nama: berasal dari mode CLI atau data lama
        for judul, jumlah in sisa.items():
            for _ in range(jumlah):
                iid = tabel_pinjam.insert("", 0, values=("(tanpa nama)", judul, "-", "-"))
                baris_aktif[iid] = (judul, None)

    # --- Report ---
    tabel_ringkas = buat_tabel(halaman["Report"], [("Keterangan", 200), ("Nilai", 360)], 5)
    tabel_ringkas.pack(fill="x")
    ttk.Label(halaman["Report"], text="Jumlah judul per kategori").pack(anchor="w", pady=(16, 4))
    tabel_kategori = buat_tabel(halaman["Report"], [("Kategori", 200), ("Jumlah", 360)])
    tabel_kategori.pack(fill="both", expand=True)

    def segarkan() -> None:
        """Memperbarui seluruh halaman setelah data berubah."""
        lap = laporan_koleksi(katalog)
        tertua = cari_tertua(katalog)

        angka["Total Judul"].config(text=lap["total_judul"])
        angka["Total Stok"].config(text=lap["total_stok"])
        angka["Sedang Dipinjam"].config(text=sum(pinjaman.values()))
        angka["Peminjam"].config(text=len(peminjam))
        isi_tabel(tabel_kritis, lap["stok_kritis"])

        aksi_reset()

        isi_tabel(tabel_peminjam, [
            (
                nama,
                sum(1 for t in transaksi if t["nama"] == nama and t["tgl_kembali"] is None),
                sum(1 for t in transaksi if t["nama"] == nama),
            )
            for nama in peminjam
        ])

        pilih_nama.config(values=peminjam)
        pilih_buku.config(values=list(katalog))
        segarkan_pinjaman()

        terbanyak = lap["kategori_terbanyak"]
        isi_tabel(tabel_ringkas, [
            ("Total judul", lap["total_judul"]),
            ("Total stok", lap["total_stok"]),
            ("Kategori terbanyak", f"{terbanyak[0]} ({terbanyak[1]})" if terbanyak else "-"),
            ("Rata-rata tahun terbit", lap["rata_rata_tahun"]),
            ("Buku tertua", f"{tertua[0]} ({tertua[2]})" if tertua else "-"),
        ])
        isi_tabel(tabel_kategori, list(lap["frekuensi_kategori"].items()))

    # --- Sidebar ---
    tombol_menu: dict[str, tk.Button] = {}

    def buka(nama: str) -> None:
        halaman[nama].tkraise()
        for label, tombol in tombol_menu.items():
            tombol.config(bg=WARNA_AKTIF if label == nama else WARNA_SIDEBAR)

    for nama in MENU:
        tombol_menu[nama] = tk.Button(
            sidebar, text=nama, anchor="w", padx=20, pady=10, bd=0, font=("Segoe UI", 11),
            bg=WARNA_SIDEBAR, fg=WARNA_TEKS, activebackground=WARNA_AKTIF,
            activeforeground=WARNA_TEKS, command=lambda n=nama: buka(n),
        )
        tombol_menu[nama].pack(fill="x")

    segarkan()
    buka("Dashboard")
    root.mainloop()
