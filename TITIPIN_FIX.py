import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


FILE_DATA = "titipin_genz_data.json"

KURS_DEFAULT = {
    "IDR": 1, "USD": 18300, "SGD": 14200, "MYR": 4400,
    "JPY": 115, "KRW": 13.5, "EUR": 20000, "THB": 540,
}

STATUS_ALUR = ["Dipesan", "Dibeli", "Dikirim", "Tiba di Indonesia", "Selesai"]
STATUS_BATAL = "Dibatalkan"

RP_PER_POIN = 10000
NILAI_POIN = 100
PEMBULATAN = 500

BIRU_TUA, BIRU, BIRU_SOFT = "#1E3A8A", "#2563EB", "#DBEAFE"
BG, PUTIH, TEKS, ABU, HIJAU, MERAH = "#EFF6FF", "#FFFFFF", "#0F172A", "#64748B", "#16A34A", "#DC2626"
FONT = ("Segoe UI", 10)
FONT_B = ("Segoe UI", 10, "bold")


def format_rp(angka):
    return "Rp " + f"{round(angka):,}".replace(",", ".")


def ubah_angka(teks):
    s = str(teks).strip().replace(",", ".")
    if not s:
        return None
    negatif = False
    if s[0] in ("+", "-"):
        negatif = s[0] == "-"
        s = s[1:]
    if not s or s == "." or s.count(".") > 1:
        return None
    if not all("0" <= c <= "9" for c in s.replace(".", "", 1)):
        return None
    nilai = float(s)
    if negatif:
        nilai = -nilai
    if nilai == float("inf") or nilai == float("-inf"):
        return None
    return nilai


def cek_level(poin):
    if poin >= 300:
        return "Gold 🥇", 5
    if poin >= 100:
        return "Silver 🥈", 2
    return "Bronze 🥉", 0


class Barang:
    KATEGORI = "Umum"
    JENIS = "Barang"

    def __init__(self, nama, harga, mata_uang, jumlah, berat):
        if type(self) is Barang:
            raise TypeError("Class Barang bersifat abstrak, gunakan class turunannya!")
        self.nama = nama
        self.mata_uang = mata_uang
        self.__harga = 0
        self.__jumlah = 1
        self.__berat = 0
        self.set_harga(harga)
        self.set_jumlah(jumlah)
        self.set_berat(berat)

    def get_harga(self):
        return self.__harga

    def set_harga(self, nilai):
        if nilai < 0:
            raise ValueError("Harga gak boleh minus!")
        self.__harga = nilai

    def get_jumlah(self):
        return self.__jumlah

    def set_jumlah(self, nilai):
        if nilai != int(nilai) or nilai < 1:
            raise ValueError("Jumlah minimal 1 dan bilangan bulat!")
        self.__jumlah = int(nilai)

    def get_berat(self):
        return self.__berat

    def set_berat(self, nilai):
        if nilai < 0:
            raise ValueError("Berat gak boleh minus!")
        self.__berat = nilai

    def tarif_per_kg(self):
        raise NotImplementedError("Subclass wajib mengisi method tarif_per_kg()")

    def margin_saran(self):
        raise NotImplementedError("Subclass wajib mengisi method margin_saran()")

    def biaya_tambahan(self, harga_rp):
        return 0

    def catatan_biaya(self):
        return "Tanpa biaya tambahan"

    def hitung_harga(self, kurs, margin, diskon_persen, poin_pakai, poin_punya):
        harga_rp = self.__harga * self.__jumlah * kurs
        ongkir = self.__berat * self.tarif_per_kg()
        tambahan = self.biaya_tambahan(harga_rp)

        modal = harga_rp + ongkir + tambahan
        untung = modal * margin / 100
        subtotal = modal + untung
        diskon = subtotal * diskon_persen / 100

        maks_poin = int(max(0, subtotal - diskon) // NILAI_POIN)
        poin_pakai = max(0, min(int(poin_pakai), poin_punya, maks_poin))
        potongan = poin_pakai * NILAI_POIN

        sisa = max(0, subtotal - diskon - potongan)
        total = int(sisa // PEMBULATAN) * PEMBULATAN
        if sisa % PEMBULATAN > 0:
            total += PEMBULATAN

        return {
            "harga_rp": harga_rp, "ongkir": ongkir, "tambahan": tambahan,
            "modal": modal, "untung": untung, "subtotal": subtotal,
            "diskon": diskon, "poin_pakai": poin_pakai, "potongan": potongan,
            "total": total, "bersih": total - modal,
            "poin_dapat": int(total // RP_PER_POIN),
        }


class Pakaian(Barang):
    KATEGORI = "Pakaian"
    def tarif_per_kg(self): return 100000
    def margin_saran(self): return 15

class Kaos(Pakaian):
    JENIS = "Kaos"
    def tarif_per_kg(self): return 90000

class Kemeja(Pakaian):
    JENIS = "Kemeja"
    def margin_saran(self): return 18
    def biaya_tambahan(self, harga_rp): return 15000 * self.get_jumlah()
    def catatan_biaya(self): return "Packing anti kusut Rp15.000/pcs"


class Elektronik(Barang):
    KATEGORI = "Elektronik"
    def tarif_per_kg(self): return 150000
    def margin_saran(self): return 10
    def biaya_tambahan(self, harga_rp): return harga_rp * 0.015
    def catatan_biaya(self): return "Asuransi 1.5%"

class HP(Elektronik):
    JENIS = "HP"
    def margin_saran(self): return 8

class Laptop(Elektronik):
    JENIS = "Laptop"
    def tarif_per_kg(self): return 160000
    def margin_saran(self): return 7
    def biaya_tambahan(self, harga_rp): return super().biaya_tambahan(harga_rp) + 50000
    def catatan_biaya(self): return "Asuransi 1.5% + packing kayu Rp50.000"


class Kosmetik(Barang):
    KATEGORI = "Kosmetik"
    def tarif_per_kg(self): return 100000
    def margin_saran(self): return 20
    def biaya_tambahan(self, harga_rp): return 10000 * self.get_jumlah()
    def catatan_biaya(self): return "Bubble wrap Rp10.000/pcs"

class Skincare(Kosmetik):
    JENIS = "Skincare"
    def margin_saran(self): return 22

class Makeup(Kosmetik):
    JENIS = "Makeup"
    def margin_saran(self): return 18


class Makanan(Barang):
    KATEGORI = "Makanan"
    def tarif_per_kg(self): return 90000
    def margin_saran(self): return 25
    def biaya_tambahan(self, harga_rp): return 5000 * self.get_jumlah()
    def catatan_biaya(self): return "Kemasan Rp5.000/pcs"

class Snack(Makanan):
    JENIS = "Snack"
    def margin_saran(self): return 20

class Cokelat(Makanan):
    JENIS = "Cokelat"
    def margin_saran(self): return 30
    def biaya_tambahan(self, harga_rp): return super().biaya_tambahan(harga_rp) + 25000
    def catatan_biaya(self): return "Kemasan Rp5.000/pcs + cold pack Rp25.000"


KATALOG = {
    "Pakaian": {"Kaos": Kaos, "Kemeja": Kemeja},
    "Elektronik": {"HP": HP, "Laptop": Laptop},
    "Kosmetik": {"Skincare": Skincare, "Makeup": Makeup},
    "Makanan": {"Snack": Snack, "Cokelat": Cokelat},
}


class Pelanggan:
    def __init__(self, nama, poin=0):
        self.nama = nama
        self.__poin = int(poin)

    def get_poin(self):
        return self.__poin

    def tambah_poin(self, jumlah):
        if jumlah < 0:
            raise ValueError("Poin gak boleh minus!")
        self.__poin += int(jumlah)

    def pakai_poin(self, jumlah):
        if jumlah < 0 or jumlah > self.__poin:
            raise ValueError("Poin tidak valid atau gak cukup!")
        self.__poin -= int(jumlah)


class Pesanan:
    def __init__(self, id_pesanan, pelanggan, barang, kurs, margin, rincian, tanggal, status):
        self.id_pesanan = id_pesanan
        self.pelanggan = pelanggan
        self.barang = barang
        self.kurs = kurs
        self.margin = margin
        self.rincian = rincian
        self.tanggal = tanggal
        self.__status = status

    def get_status(self):
        return self.__status

    def bisa_diproses(self):
        return self.__status not in ("Selesai", STATUS_BATAL)

    def maju_status(self):
        if not self.bisa_diproses():
            raise ValueError(f"Pesanan sudah {self.__status}")
        self.__status = STATUS_ALUR[STATUS_ALUR.index(self.__status) + 1]
        return self.__status

    def batalkan(self):
        if not self.bisa_diproses():
            raise ValueError("Pesanan gak bisa dibatalkan")
        self.__status = STATUS_BATAL

    def ke_dict(self):
        return {
            "id": self.id_pesanan, "tanggal": self.tanggal, "pelanggan": self.pelanggan,
            "kategori": self.barang.KATEGORI, "jenis": self.barang.JENIS,
            "nama_barang": self.barang.nama, "harga": self.barang.get_harga(),
            "mata_uang": self.barang.mata_uang, "jumlah": self.barang.get_jumlah(),
            "berat": self.barang.get_berat(), "kurs": self.kurs,
            "margin": self.margin, "status": self.__status, "rincian": self.rincian,
        }


class TitipinApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Titipin 💙 Sistem Jastip Simpel")
        self.geometry("960x640")
        self.config(bg=BG)

        self.pesanan_list = []
        self.pelanggan_dict = {}
        self.id_berikut = 1
        self.barang_aktif = None
        self.muat_data()

        self.atur_tampilan()
        self.buat_tabs()
        self.ganti_kategori()
        self.refresh_semua()

    def atur_tampilan(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 7), font=FONT_B, background=BIRU_SOFT, foreground=BIRU_TUA)
        style.map("TNotebook.Tab", background=[("selected", BIRU)], foreground=[("selected", PUTIH)])
        style.configure("Treeview", rowheight=28, font=FONT)
        style.configure("Treeview.Heading", font=FONT_B, background=BIRU, foreground=PUTIH)

        header = tk.Frame(self, bg=BIRU, pady=12, padx=18)
        header.pack(fill="x")
        tk.Label(header, text="📦 Titipin", bg=BIRU, fg=PUTIH, font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(header, text="  jastip gampang, cuan lancar ✨", bg=BIRU, fg=BIRU_SOFT, font=FONT).pack(side="left")

    def buat_tabs(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=12)

        self.tab_hitung = tk.Frame(nb, bg=BG, padx=8, pady=8)
        self.tab_daftar = tk.Frame(nb, bg=BG, padx=8, pady=8)
        self.tab_poin = tk.Frame(nb, bg=BG, padx=8, pady=8)
        nb.add(self.tab_hitung, text="🧮 Hitung & Pesan")
        nb.add(self.tab_daftar, text="📋 Daftar Titipan")
        nb.add(self.tab_poin, text="⭐ Poin Member")

        self.isi_tab_hitung()
        self.isi_tab_daftar()
        self.isi_tab_poin()

    def isi_tab_hitung(self):
        self.vars = {
            "pelanggan": tk.StringVar(),
            "barang": tk.StringVar(),
            "kategori": tk.StringVar(value="Pakaian"),
            "jenis": tk.StringVar(value="Kaos"),
            "uang": tk.StringVar(value="USD"),
            "harga": tk.StringVar(value="0"),
            "kurs": tk.StringVar(value=str(KURS_DEFAULT["USD"])),
            "jumlah": tk.StringVar(value="1"),
            "berat": tk.StringVar(value="0.5"),
            "margin": tk.IntVar(value=15),
            "poin": tk.StringVar(value="0"),
        }

        kiri = tk.Frame(self.tab_hitung, bg=PUTIH, highlightbackground=BIRU_SOFT, highlightthickness=2, padx=14, pady=12)
        kiri.pack(side="left", fill="both", expand=True, padx=(0, 6))
        kiri.columnconfigure(1, weight=1)

        kanan = tk.Frame(self.tab_hitung, bg=PUTIH, highlightbackground=BIRU_SOFT, highlightthickness=2, padx=14, pady=12)
        kanan.pack(side="left", fill="both", expand=True, padx=(6, 0))
        kanan.columnconfigure(1, weight=1)

        tk.Label(kiri, text="📝 Isi Pesanan", bg=PUTIH, fg=BIRU_TUA, font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        baris_entry = [
            (1, "👤 Nama Pelanggan", "pelanggan"),
            (3, "🛍️ Nama Barang", "barang"),
            (7, "💵 Harga Asal", "harga"),
            (8, "📈 Kurs ke Rupiah", "kurs"),
            (9, "🔢 Jumlah", "jumlah"),
            (10, "⚖️ Berat Total (kg)", "berat"),
            (12, "⭐ Tukar Poin", "poin"),
        ]
        for r, teks, key in baris_entry:
            tk.Label(kiri, text=teks, bg=PUTIH, fg=TEKS, font=FONT).grid(row=r, column=0, sticky="w", pady=4)
            tk.Entry(kiri, textvariable=self.vars[key], bg=BG, font=FONT, relief="flat",
                     highlightthickness=1, highlightbackground=BIRU_SOFT).grid(row=r, column=1, sticky="ew", pady=4, ipady=3)

        self.lbl_member = tk.Label(kiri, text="", bg=PUTIH, fg=BIRU, font=FONT_B)
        self.lbl_member.grid(row=2, column=1, sticky="w")

        tk.Label(kiri, text="🗂️ Kategori", bg=PUTIH, fg=TEKS, font=FONT).grid(row=4, column=0, sticky="w", pady=4)
        cb_kat = ttk.Combobox(kiri, textvariable=self.vars["kategori"], state="readonly", values=list(KATALOG.keys()))
        cb_kat.grid(row=4, column=1, sticky="ew", pady=4)
        cb_kat.bind("<<ComboboxSelected>>", self.ganti_kategori)

        tk.Label(kiri, text="🏷️ Jenis Barang", bg=PUTIH, fg=TEKS, font=FONT).grid(row=5, column=0, sticky="w", pady=4)
        self.cb_jenis = ttk.Combobox(kiri, textvariable=self.vars["jenis"], state="readonly")
        self.cb_jenis.grid(row=5, column=1, sticky="ew", pady=4)
        self.cb_jenis.bind("<<ComboboxSelected>>", self.ganti_jenis)

        tk.Label(kiri, text="💱 Mata Uang", bg=PUTIH, fg=TEKS, font=FONT).grid(row=6, column=0, sticky="w", pady=4)
        cb_uang = ttk.Combobox(kiri, textvariable=self.vars["uang"], state="readonly", values=list(KURS_DEFAULT.keys()))
        cb_uang.grid(row=6, column=1, sticky="ew", pady=4)
        cb_uang.bind("<<ComboboxSelected>>", lambda e: self.vars["kurs"].set(str(KURS_DEFAULT[self.vars["uang"].get()])))

        tk.Label(kiri, text="🎯 Margin (%)", bg=PUTIH, fg=TEKS, font=FONT).grid(row=11, column=0, sticky="w", pady=4)
        tk.Scale(kiri, from_=0, to=100, orient="horizontal", variable=self.vars["margin"],
                 bg=PUTIH, fg=BIRU_TUA, troughcolor=BIRU_SOFT, highlightthickness=0).grid(row=11, column=1, sticky="ew")

        self.lbl_jenis = tk.Label(kiri, text="", bg=PUTIH, fg=ABU, font=("Segoe UI", 9), wraplength=320, justify="left")
        self.lbl_jenis.grid(row=13, column=0, columnspan=2, sticky="w", pady=(6, 0))

        frm_btn = tk.Frame(kiri, bg=PUTIH)
        frm_btn.grid(row=14, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        tk.Button(frm_btn, text="💾 Simpan Pesanan", command=self.simpan_pesanan, bg=BIRU, fg=PUTIH,
                  font=FONT_B, relief="flat", pady=7, cursor="hand2").pack(side="left", expand=True, fill="x", padx=(0, 4))
        tk.Button(frm_btn, text="🔄 Reset", command=self.reset_form, bg=ABU, fg=PUTIH,
                  font=FONT_B, relief="flat", pady=7, cursor="hand2").pack(side="left", expand=True, fill="x", padx=(4, 0))

        tk.Label(kanan, text="🧾 Rincian Harga", bg=PUTIH, fg=BIRU_TUA, font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self.lbl_hasil = {}
        daftar_rincian = [
            ("harga_rp", "Harga barang"), ("ongkir", "Ongkir & handling"),
            ("tambahan", "Biaya tambahan jenis"), ("modal", "Total modal"),
            ("untung", "Keuntungan margin"), ("subtotal", "Subtotal"),
            ("diskon", "Diskon member"), ("potongan", "Potongan poin"),
        ]
        for idx, (key, teks) in enumerate(daftar_rincian, start=1):
            tk.Label(kanan, text=teks, bg=PUTIH, fg=TEKS, font=FONT).grid(row=idx, column=0, sticky="w", pady=4)
            self.lbl_hasil[key] = tk.Label(kanan, text="-", bg=PUTIH, fg=TEKS, font=FONT)
            self.lbl_hasil[key].grid(row=idx, column=1, sticky="e", pady=4)

        kotak = tk.Frame(kanan, bg=BIRU, padx=12, pady=10)
        kotak.grid(row=9, column=0, columnspan=2, sticky="ew", pady=12)
        tk.Label(kotak, text="HARGA AKHIR 💸", bg=BIRU, fg=BIRU_SOFT, font=FONT_B).pack(anchor="w")
        self.lbl_hasil["total"] = tk.Label(kotak, text="-", bg=BIRU, fg=PUTIH, font=("Segoe UI", 22, "bold"))
        self.lbl_hasil["total"].pack(anchor="w")

        tk.Label(kanan, text="💰 Cuan bersih", bg=PUTIH, fg=TEKS, font=FONT_B).grid(row=10, column=0, sticky="w", pady=4)
        self.lbl_hasil["bersih"] = tk.Label(kanan, text="-", bg=PUTIH, fg=HIJAU, font=FONT_B)
        self.lbl_hasil["bersih"].grid(row=10, column=1, sticky="e", pady=4)

        tk.Label(kanan, text="⭐ Poin didapat", bg=PUTIH, fg=TEKS, font=FONT).grid(row=11, column=0, sticky="w", pady=4)
        self.lbl_hasil["poin_dapat"] = tk.Label(kanan, text="-", bg=PUTIH, fg=BIRU, font=FONT_B)
        self.lbl_hasil["poin_dapat"].grid(row=11, column=1, sticky="e", pady=4)

        self.lbl_info = tk.Label(kanan, text="", bg=PUTIH, fg=MERAH, font=FONT, wraplength=350, justify="left")
        self.lbl_info.grid(row=12, column=0, columnspan=2, sticky="w", pady=(8, 0))

        for k in ("pelanggan", "jenis", "harga", "kurs", "jumlah", "berat", "margin", "poin"):
            self.vars[k].trace_add("write", self.hitung_ulang)

    def isi_tab_daftar(self):
        baris_stat = tk.Frame(self.tab_daftar, bg=BG)
        baris_stat.pack(fill="x", pady=(0, 8))
        self.lbl_stat = {}
        for key, judul in [("aktif", "📦 Titipan Aktif"), ("omzet", "💵 Omzet Selesai"), ("cuan", "💰 Cuan Selesai")]:
            k = tk.Frame(baris_stat, bg=PUTIH, highlightbackground=BIRU_SOFT, highlightthickness=2, padx=12, pady=6)
            k.pack(side="left", fill="x", expand=True, padx=3)
            tk.Label(k, text=judul, bg=PUTIH, fg=ABU, font=("Segoe UI", 9)).pack(anchor="w")
            self.lbl_stat[key] = tk.Label(k, text="0", bg=PUTIH, fg=BIRU, font=("Segoe UI", 14, "bold"))
            self.lbl_stat[key].pack(anchor="w")

        baris_filter = tk.Frame(self.tab_daftar, bg=BG)
        baris_filter.pack(fill="x", pady=(0, 6))
        tk.Label(baris_filter, text="🔍 Filter Status:", bg=BG, fg=BIRU_TUA, font=FONT_B).pack(side="left")
        self.v_filter = tk.StringVar(value="Semua")
        cb = ttk.Combobox(baris_filter, textvariable=self.v_filter, state="readonly",
                          values=["Semua"] + STATUS_ALUR + [STATUS_BATAL])
        cb.pack(side="left", padx=8)
        cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_daftar())

        kolom = ("ID", "Tanggal", "Pelanggan", "Barang", "Jenis", "Harga Akhir", "Status")
        lebar = (45, 85, 120, 150, 140, 115, 135)
        self.tabel = ttk.Treeview(self.tab_daftar, columns=kolom, show="headings", height=12)
        for col, w in zip(kolom, lebar):
            self.tabel.heading(col, text=col)
            self.tabel.column(col, width=w, anchor="e" if col == "Harga Akhir" else "w")
        self.tabel.pack(fill="both", expand=True)

        baris_btn = tk.Frame(self.tab_daftar, bg=BG)
        baris_btn.pack(fill="x", pady=(8, 0))
        tk.Button(baris_btn, text="➡️ Status Berikutnya", command=self.status_berikutnya,
                  bg=BIRU, fg=PUTIH, font=FONT_B, relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left", padx=(0, 8))
        tk.Button(baris_btn, text="❌ Batalin Pesanan", command=self.batalkan_pesanan,
                  bg=MERAH, fg=PUTIH, font=FONT_B, relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left")

    def isi_tab_poin(self):
        info = ("• Belanja Rp10.000 = 1 poin (masuk saat status Selesai)  |  1 poin = potongan Rp100\n"
                "• Level: Bronze 🥉 (0 poin, 0%)  |  Silver 🥈 (100 poin, 2%)  |  Gold 🥇 (300 poin, 5%)")
        tk.Label(self.tab_poin, text=info, bg=PUTIH, fg=TEKS, font=FONT, justify="left",
                 highlightbackground=BIRU_SOFT, highlightthickness=2, padx=12, pady=10).pack(fill="x", pady=(0, 8))

        kolom = ("Pelanggan", "Poin", "Level", "Jumlah Pesanan")
        self.tabel_poin = ttk.Treeview(self.tab_poin, columns=kolom, show="headings", height=12)
        for col in kolom:
            self.tabel_poin.heading(col, text=col)
            self.tabel_poin.column(col, width=180, anchor="w")
        self.tabel_poin.pack(fill="both", expand=True)

    def ganti_kategori(self, event=None):
        daftar = list(KATALOG[self.vars["kategori"].get()].keys())
        self.cb_jenis.config(values=daftar)
        self.vars["jenis"].set(daftar[0])
        self.ganti_jenis()

    def ganti_jenis(self, event=None):
        kelas = KATALOG[self.vars["kategori"].get()][self.vars["jenis"].get()]
        contoh = kelas("contoh", 0, "IDR", 1, 0)
        self.vars["margin"].set(contoh.margin_saran())
        self.lbl_jenis.config(
            text=f"💡 Margin saran {contoh.margin_saran()}% • Ongkir {format_rp(contoh.tarif_per_kg())}/kg • {contoh.catatan_biaya()}")

    def kosongkan_hasil(self, pesan):
        for lbl in self.lbl_hasil.values():
            lbl.config(text="-")
        self.lbl_info.config(text=pesan)

    def hitung_ulang(self, *args):
        nama = self.vars["pelanggan"].get().strip().title()
        poin_punya = self.pelanggan_dict[nama].get_poin() if nama in self.pelanggan_dict else 0
        level, diskon = cek_level(poin_punya)
        self.lbl_member.config(text=f"⭐ Poin: {poin_punya} | Level: {level} (diskon {diskon}%)")

        harga = ubah_angka(self.vars["harga"].get())
        kurs = ubah_angka(self.vars["kurs"].get())
        jumlah = ubah_angka(self.vars["jumlah"].get())
        berat = ubah_angka(self.vars["berat"].get())
        poin = ubah_angka(self.vars["poin"].get()) or 0

        self.barang_aktif = None
        if None in (harga, kurs, jumlah, berat) or kurs <= 0:
            self.kosongkan_hasil("Isi angka yang benar (kurs > 0) ya 🙏")
            return
        if harga < 0:
            self.kosongkan_hasil("Harga gak boleh minus!")
            return
        if jumlah != int(jumlah) or jumlah < 1:
            self.kosongkan_hasil("Jumlah minimal 1 dan bilangan bulat!")
            return
        if berat < 0:
            self.kosongkan_hasil("Berat gak boleh minus!")
            return

        kelas = KATALOG[self.vars["kategori"].get()][self.vars["jenis"].get()]
        barang = kelas(self.vars["barang"].get().strip() or "(tanpa nama)",
                       harga, self.vars["uang"].get(), jumlah, berat)

        self.barang_aktif = barang
        hasil = barang.hitung_harga(kurs, self.vars["margin"].get(), diskon, poin, poin_punya)
        for k in ("harga_rp", "ongkir", "tambahan", "modal", "untung", "subtotal", "diskon", "potongan", "total", "bersih"):
            self.lbl_hasil[k].config(text=format_rp(hasil[k]))
        self.lbl_hasil["poin_dapat"].config(text=f"{hasil['poin_dapat']} poin")
        self.lbl_info.config(text="⚠️ Harga di bawah modal!" if hasil["bersih"] < 0 else "")

    def reset_form(self):
        self.vars["barang"].set("")
        self.vars["harga"].set("0")
        self.vars["jumlah"].set("1")
        self.vars["berat"].set("0.5")
        self.vars["poin"].set("0")
        self.ganti_jenis()

    def simpan_pesanan(self):
        nama = self.vars["pelanggan"].get().strip().title()
        nama_barang = self.vars["barang"].get().strip()
        if not nama or not nama_barang or not self.barang_aktif or self.barang_aktif.get_harga() <= 0:
            messagebox.showwarning("Titipin", "Nama pelanggan, nama barang, dan harga wajib diisi benar!")
            return

        if nama not in self.pelanggan_dict:
            self.pelanggan_dict[nama] = Pelanggan(nama)
        pel = self.pelanggan_dict[nama]
        _, diskon = cek_level(pel.get_poin())

        kurs = ubah_angka(self.vars["kurs"].get())
        margin = self.vars["margin"].get()
        poin_minta = ubah_angka(self.vars["poin"].get()) or 0
        rincian = self.barang_aktif.hitung_harga(kurs, margin, diskon, poin_minta, pel.get_poin())

        pel.pakai_poin(rincian["poin_pakai"])
        pesanan = Pesanan(self.id_berikut, nama, self.barang_aktif, kurs, margin,
                          rincian, datetime.now().strftime("%d-%m-%Y"), STATUS_ALUR[0])
        self.pesanan_list.append(pesanan)
        self.id_berikut += 1
        self.simpan_data()

        messagebox.showinfo("Titipin", f"Pesanan #{pesanan.id_pesanan} tersimpan ✨\nTotal: {format_rp(rincian['total'])}")
        self.reset_form()
        self.refresh_semua()

    def ambil_pesanan_terpilih(self):
        pilih = self.tabel.selection()
        if not pilih:
            messagebox.showinfo("Titipin", "Pilih pesanan di tabel dulu ya!")
            return None
        id_cari = int(pilih[0])
        return next((p for p in self.pesanan_list if p.id_pesanan == id_cari), None)

    def status_berikutnya(self):
        pesanan = self.ambil_pesanan_terpilih()
        if not pesanan:
            return
        if not pesanan.bisa_diproses():
            messagebox.showinfo("Titipin", f"Pesanan sudah {pesanan.get_status()}")
            return
        status_baru = pesanan.maju_status()
        if status_baru == "Selesai":
            poin = pesanan.rincian["poin_dapat"]
            self.pelanggan_dict[pesanan.pelanggan].tambah_poin(poin)
            messagebox.showinfo("Titipin", f"Pesanan selesai 🎉\n{pesanan.pelanggan} dapat {poin} poin!")
        self.simpan_data()
        self.refresh_semua()

    def batalkan_pesanan(self):
        pesanan = self.ambil_pesanan_terpilih()
        if not pesanan or not pesanan.bisa_diproses():
            if pesanan:
                messagebox.showinfo("Titipin", "Pesanan ini gak bisa dibatalkan.")
            return
        if messagebox.askyesno("Titipin", f"Batalkan pesanan #{pesanan.id_pesanan}?"):
            pesanan.batalkan()
            self.pelanggan_dict[pesanan.pelanggan].tambah_poin(pesanan.rincian["poin_pakai"])
            self.simpan_data()
            self.refresh_semua()

    def refresh_daftar(self):
        self.tabel.delete(*self.tabel.get_children())
        flt = self.v_filter.get()
        aktif, omzet, cuan = 0, 0, 0
        for p in reversed(self.pesanan_list):
            st = p.get_status()
            if flt in ("Semua", st):
                self.tabel.insert("", "end", iid=str(p.id_pesanan),
                                  values=(p.id_pesanan, p.tanggal, p.pelanggan, p.barang.nama,
                                          f"{p.barang.KATEGORI} > {p.barang.JENIS}",
                                          format_rp(p.rincian["total"]), st))
            if st == "Selesai":
                omzet += p.rincian["total"]
                cuan += p.rincian["total"] - p.rincian["modal"]
            elif st != STATUS_BATAL:
                aktif += 1
        self.lbl_stat["aktif"].config(text=str(aktif))
        self.lbl_stat["omzet"].config(text=format_rp(omzet))
        self.lbl_stat["cuan"].config(text=format_rp(cuan))

    def refresh_poin(self):
        self.tabel_poin.delete(*self.tabel_poin.get_children())
        for pel in sorted(self.pelanggan_dict.values(), key=lambda x: x.get_poin(), reverse=True):
            jml = sum(1 for p in self.pesanan_list if p.pelanggan == pel.nama)
            lvl, _ = cek_level(pel.get_poin())
            self.tabel_poin.insert("", "end", values=(pel.nama, pel.get_poin(), lvl, jml))

    def refresh_semua(self):
        self.refresh_daftar()
        self.refresh_poin()
        self.hitung_ulang()

    def simpan_data(self):
        data = {
            "id_berikut": self.id_berikut,
            "pelanggan": {n: p.get_poin() for n, p in self.pelanggan_dict.items()},
            "pesanan": [p.ke_dict() for p in self.pesanan_list],
        }
        f = open(FILE_DATA, "w", encoding="utf-8")
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.close()

    def muat_data(self):
        f = open(FILE_DATA, "a+", encoding="utf-8")
        f.seek(0)
        isi = f.read().strip()
        f.close()
        if not isi:
            return
        data = json.loads(isi)
        for nama, poin in data.get("pelanggan", {}).items():
            self.pelanggan_dict[nama] = Pelanggan(nama, poin)
        for d in data.get("pesanan", []):
            kelas = KATALOG[d["kategori"]][d["jenis"]]
            brg = kelas(d["nama_barang"], d["harga"], d["mata_uang"], d["jumlah"], d["berat"])
            self.pesanan_list.append(Pesanan(d["id"], d["pelanggan"], brg, d["kurs"],
                                             d["margin"], d["rincian"], d["tanggal"], d["status"]))
        self.id_berikut = data.get("id_berikut", 1)


if __name__ == "__main__":
    TitipinApp().mainloop()