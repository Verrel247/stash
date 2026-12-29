"""Pengujian otomatis STASH (assert, seperti materi Meet 14). Jalankan: python uji_stash.py"""
import random
from stash_final import (Pencarian, BubbleSort, SelectionSort, InsertionSort, Stash,
                       Pengeluaran, StatusAman, StatusPeringatan, StatusMelebihi, AplikasiStash)

ALGO = [BubbleSort(), SelectionSort(), InsertionSort()]


def uji_sort():
    kasus = [[], [5], [1, 2, 3, 4], [4, 3, 2, 1], [3, 1, 3, 2, 1], [2, 2, 2]]
    kasus += [[random.randint(0, 20) for _ in range(15)] for _ in range(30)]
    for a in ALGO:
        for data in kasus:
            asli = data.copy()
            naik, _ = a.urutkan(data)
            turun, _ = a.urutkan(data, menurun=True)
            assert naik == sorted(data), (a.nama, data)
            assert turun == sorted(data, reverse=True), (a.nama, data)
            assert data == asli, "list asli tidak boleh berubah"
    # stabilitas: nilai sama mempertahankan urutan input
    rec = [("a", 2), ("b", 1), ("c", 2), ("d", 1)]
    for a in ALGO:
        hasil, _ = a.urutkan(rec, key=lambda r: r[1])
        if a.nama != "Selection Sort":  # selection sort memang tidak stabil
            assert [r[0] for r in hasil] == ["b", "d", "a", "c"], a.nama
    # bubble sort berhenti dini pada data terurut
    _, st = BubbleSort().urutkan([1, 2, 3, 4, 5, 6, 7, 8])
    assert st.perbandingan == 7 and st.pertukaran == 0


def uji_search():
    data = [40, 15, 63, 8, 63]
    assert Pencarian.linear(data, 63) == (2, 3)          # match pertama
    assert Pencarian.linear(data, 99) == (-1, 5)
    assert Pencarian.linear([], 1) == (-1, 0)
    terurut = [1, 3, 5, 7, 9, 11]
    for i, v in enumerate(terurut):
        assert Pencarian.binary(terurut, v)[0] == i
    assert Pencarian.binary(terurut, 4)[0] == -1
    assert Pencarian.binary([], 1) == (-1, 0)
    assert Pencarian.binary([7], 7)[0] == 0               # batas: 1 elemen
    assert Pencarian.binary([1, 2, 2, 2, 3], 2)[0] in (1, 2, 3)


def uji_stash():
    s = Stash(batas=100000)
    s.catat(20000, "Makan"); s.catat(15000, "transport"); s.catat(20000, "makan")
    assert s.total == 55000 and s.sisa == 45000
    assert s.ringkasan_kategori() == {"makan": 40000, "transport": 15000}
    assert isinstance(s.status, StatusAman)
    s.catat(30000, "jajan")
    assert isinstance(s.status, StatusPeringatan)        # 85%
    s.catat(20000, "game")
    assert isinstance(s.status, StatusMelebihi) and "5000" in s.status.pesan(s.total, s.batas)
    hasil, checks = s.cari_kategori("MAKAN")
    assert [p.id for p in hasil] == [1, 3] and checks == 5
    assert [p.id for p in s.cari_jumlah(20000)[0]] == [1, 3, 5]
    assert s.cari_jumlah(1)[0] == []
    urut, _ = s.urutkan(BubbleSort(), "jumlah", menurun=True)
    assert [p.jumlah for p in urut] == [30000, 20000, 20000, 20000, 15000]
    assert [p.id for p in urut[1:4]] == [5, 3, 1]  # seri: id lebih besar dulu saat menurun
    # validasi & enkapsulasi
    for salah in (0, -5):
        try:
            s.catat(salah, "x"); assert False
        except ValueError:
            pass
    try:
        s.atur_batas(0); assert False
    except ValueError:
        pass
    s.daftar.clear()                                      # hanya menghapus salinan
    assert len(s.daftar) == 5
    try:
        Pengeluaran(1, 5, "a").jumlah = -1; assert False
    except ValueError:
        pass


def uji_aplikasi():
    masukan = iter(["abc", "100000", "0", "catat pengeluaran", "0", "x", "25000", "makan",
                    "catat pengeluaran", "90000", "jajan", "cari", "1", "makan",
                    "urutkan", "1", "2", "3", "ringkasan", "riwayat", "ngawur", "atur batas", "50000", "riwayat batas", "selesai"])
    keluar = []
    AplikasiStash(masukan=lambda _="": next(masukan), keluaran=keluar.append).jalankan()
    teks = "\n".join(keluar)
    for harus in ("Input tidak valid", "Pesan salah", "merah", "Ditemukan 1 data", "Insertion Sort",
                  "Aksi tidak dikenali", "Terima kasih", "Status: hijau", "Status: merah", "Perubahan ke-2: Rp50000"):
        assert harus in teks, harus


if __name__ == "__main__":
    uji_sort(); uji_search(); uji_stash(); uji_aplikasi()
    print("Semua pengujian lulus.")
