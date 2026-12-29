"""Sistem Informasi Perpustakaan: Katalog, Sirkulasi & Analisis (Studi Kasus 4)."""

# Variabel global katalog awal: {judul: (penulis, tahun, stok, kategori)}
katalog_global = {
    "Pengantar Algoritma": ("Cormen", 2009, 4, "Informatika"),
    "Struktur Data Python": ("Budi Santoso", 2021, 2, "Informatika"),
    "Basis Data Relasional": ("Ramez Elmasri", 2016, 1, "Basis Data"),
    "Sejarah Nusantara": ("Sartono Kartodirdjo", 1992, 5, "Sejarah"),
    "Pemrograman Web Modern": ("Rina Wijaya", 2023, 0, "Web"),
}

# Variabel global pencatat jumlah eksemplar yang sedang dipinjam per judul
buku_dipinjam_global = {}


def cari_buku(katalog, kata_kunci):
    """Mencari buku berdasarkan kata kunci judul (case-insensitive) dengan Linear Search."""
    kunci_bersih = kata_kunci.strip().lower()
    hasil = []

    # Jika kata kunci kosong atau katalog kosong, kembalikan list kosong
    if kunci_bersih == "" or len(katalog) == 0:
        return hasil

    # Linear Search: periksa satu per satu entri pada dictionary katalog
    for judul, info in katalog.items():
        if kunci_bersih in judul.lower():
            # Simpan sebagai tuple (judul, info_tuple)
            hasil.append((judul, info))

    return hasil


def _cari_tertua_rekursif(daftar_buku, kiri, kanan):
    """Membantu cari_tertua() menemukan buku dengan tahun terbit terkecil (Divide and Conquer)."""
    # Base case: hanya tersisa satu elemen
    if kiri == kanan:
        return daftar_buku[kiri]

    # Divide: bagi rentang menjadi dua bagian
    tengah = (kiri + kanan) // 2
    kandidat_kiri = _cari_tertua_rekursif(daftar_buku, kiri, tengah)
    kandidat_kanan = _cari_tertua_rekursif(daftar_buku, tengah + 1, kanan)

    # Conquer & Combine: bandingkan tahun terbit (indeks ke-2 pada tuple)
    if kandidat_kiri[2] <= kandidat_kanan[2]:
        return kandidat_kiri
    return kandidat_kanan


def cari_tertua(katalog):
    """Mengembalikan tuple (judul, penulis, tahun, stok, kategori) buku tertua."""
    if len(katalog) == 0:
        return None

    # Ubah dictionary katalog menjadi list berisi tuple agar bisa diproses Divide and Conquer
    daftar_buku = []
    for judul, info in katalog.items():
        penulis, tahun, stok, kategori = info
        daftar_buku.append((judul, penulis, tahun, stok, kategori))

    return _cari_tertua_rekursif(daftar_buku, 0, len(daftar_buku) - 1)


def pinjam_buku(katalog, dipinjam, judul):
    """Memproses peminjaman 1 eksemplar buku dengan validasi keberadaan dan stok."""
    if judul not in katalog:
        return False, "Buku '" + judul + "' tidak ditemukan di katalog."

    penulis, tahun, stok, kategori = katalog[judul]

    # Validasi stok habis
    if stok <= 0:
        return False, "Gagal meminjam '" + judul + "': stok sedang kosong (0)."

    # Perbarui stok di katalog (tuple baru karena tuple bersifat immutable)
    stok_baru = stok - 1
    katalog[judul] = (penulis, tahun, stok_baru, kategori)

    # Catat jumlah yang sedang dipinjam
    jumlah_sekarang = dipinjam.get(judul, 0)
    dipinjam[judul] = jumlah_sekarang + 1

    return True, "Berhasil meminjam '" + judul + "'. Sisa stok: " + str(stok_baru) + "."


def kembalikan_buku(katalog, dipinjam, judul):
    """Memproses pengembalian 1 eksemplar buku dengan validasi status peminjaman."""
    if judul not in katalog:
        return False, "Buku '" + judul + "' tidak terdaftar di katalog."

    jumlah_dipinjam = dipinjam.get(judul, 0)

    # Validasi buku yang tidak sedang dipinjam
    if jumlah_dipinjam <= 0:
        return False, "Gagal mengembalikan: '" + judul + "' tidak sedang dipinjam."

    penulis, tahun, stok, kategori = katalog[judul]
    stok_baru = stok + 1
    katalog[judul] = (penulis, tahun, stok_baru, kategori)
    dipinjam[judul] = jumlah_dipinjam - 1

    return True, "Berhasil mengembalikan '" + judul + "'. Stok sekarang: " + str(stok_baru) + "."


def laporan_koleksi(katalog):
    """Menghitung statistik koleksi dan mengembalikannya dalam bentuk dictionary."""
    if len(katalog) == 0:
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
    stok_kritis = []          # List berisi tuple (judul, stok) untuk stok <= 2
    frekuensi_kategori = {}   # Dict frekuensi: {kategori: jumlah_judul}

    for judul, info in katalog.items():
        _, tahun, stok, kategori = info
        total_judul += 1
        total_stok += stok
        total_tahun += tahun

        if stok <= 2:
            stok_kritis.append((judul, stok))

        if kategori in frekuensi_kategori:
            frekuensi_kategori[kategori] += 1
        else:
            frekuensi_kategori[kategori] = 1

    # Cari kategori dengan jumlah judul terbanyak tanpa memakai sorted()/max()
    kategori_terbanyak = None
    jumlah_terbanyak = -1
    for kategori, jumlah in frekuensi_kategori.items():
        if jumlah > jumlah_terbanyak:
            jumlah_terbanyak = jumlah
            kategori_terbanyak = kategori

    rata_rata_tahun = total_tahun / total_judul

    return {
        "total_judul": total_judul,
        "total_stok": total_stok,
        "stok_kritis": stok_kritis,
        "frekuensi_kategori": frekuensi_kategori,
        "kategori_terbanyak": (kategori_terbanyak, jumlah_terbanyak),
        "rata_rata_tahun": rata_rata_tahun,
    }


def tampilkan_menu():
    """Menampilkan menu utama sistem informasi perpustakaan."""
    print("\n=== SISTEM INFORMASI PERPUSTAKAAN ===")
    print("1. Cari buku")
    print("2. Pinjam buku")
    print("3. Kembalikan buku")
    print("4. Laporan koleksi")
    print("5. Keluar")


def main():
    """Menjalankan alur utama program berbasis perulangan while."""
    katalog = katalog_global
    dipinjam = buku_dipinjam_global

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu (1-5): ").strip()

        if pilihan == "1":
            kata_kunci = input("Masukkan kata kunci judul: ")
            hasil = cari_buku(katalog, kata_kunci)
            if len(hasil) == 0:
                print("Tidak ada buku yang cocok.")
            else:
                print("Hasil pencarian:")
                for judul, info in hasil:
                    penulis, tahun, stok, kategori = info
                    print(
                        "- " + judul
                        + " | Penulis: " + penulis
                        + " | Tahun: " + str(tahun)
                        + " | Stok: " + str(stok)
                        + " | Kategori: " + kategori
                    )

        elif pilihan == "2":
            judul = input("Masukkan judul buku yang ingin dipinjam: ").strip()
            _, pesan = pinjam_buku(katalog, dipinjam, judul)
            print("Status sirkulasi:", pesan)

        elif pilihan == "3":
            judul = input("Masukkan judul buku yang ingin dikembalikan: ").strip()
            _, pesan = kembalikan_buku(katalog, dipinjam, judul)
            print("Status sirkulasi:", pesan)

        elif pilihan == "4":
            laporan = laporan_koleksi(katalog)
            tertua = cari_tertua(katalog)

            print("\n--- LAPORAN ANALISIS KOLEKSI ---")
            print("Total judul            :", laporan["total_judul"])
            print("Total stok             :", laporan["total_stok"])
            print("Daftar stok kritis (<=2):", laporan["stok_kritis"])
            print("Frekuensi kategori     :", laporan["frekuensi_kategori"])
            print("Kategori terbanyak     :", laporan["kategori_terbanyak"])
            print("Rata-rata tahun terbit :", round(laporan["rata_rata_tahun"], 2))

            if tertua is None:
                print("Buku tertua            : Tidak ada data")
            else:
                judul_t, penulis_t, tahun_t, stok_t, kategori_t = tertua
                print(
                    "Buku tertua            : "
                    + judul_t
                    + " (" + penulis_t + ", " + str(tahun_t) + ", stok " + str(stok_t) + ", " + kategori_t + ")"
                )

        elif pilihan == "5":
            print("Program selesai. Terima kasih.")
            break

        else:
            print("Input menu tidak valid. Masukkan angka 1 sampai 5.")
            continue


if __name__ == "__main__":
    main()
