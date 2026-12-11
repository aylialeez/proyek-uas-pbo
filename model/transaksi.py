from model.connectiondb import Connection
from model.user import Pelanggan


class Transaksi:
    PENGAMBILAN = ("Pick Up", "Diantar")
    PEMBAYARAN = ("QRIS", "Transfer Bank", "Tunai")
    STATUS_PICKUP = ("Diproses", "Siap Diambil", "Selesai")
    STATUS_DIANTAR = ("Diproses", "Siap Diantar", "Selesai")
    STATUS = ("Diproses", "Siap Diambil", "Siap Diantar", "Selesai")

    WILAYAH_KOTA = "Kota Blitar"
    WILAYAH_KABUPATEN = "Kabupaten Blitar"
    ONGKIR = {
        WILAYAH_KOTA: 0,
        WILAYAH_KABUPATEN: 20000,
    }
    WILAYAH_PILIHAN = (
        (WILAYAH_KOTA, "Kota Blitar (Gratis Ongkir)"),
        (WILAYAH_KABUPATEN, "Kabupaten Blitar (Rp 20.000)"),
    )

    def __init__(self, id_transaksi=None, id_pelanggan=None, tanggal=None,
                 metode_pengambilan="", metode_pembayaran="", alamat=None,
                 wilayah=None, ongkir=0, total_harga=0, status_transaksi="Diproses"):
        self.__id_transaksi = id_transaksi
        self.__id_pelanggan = id_pelanggan
        self.__tanggal = tanggal
        self.__metode_pengambilan = metode_pengambilan
        self.__metode_pembayaran = metode_pembayaran
        self.__alamat = alamat
        self.__wilayah = wilayah
        self.__ongkir = ongkir
        self.__total_harga = total_harga
        self.__status_transaksi = status_transaksi

    # ---------- getter ----------
    def get_id_transaksi(self):
        return self.__id_transaksi

    def get_id_pelanggan(self):
        return self.__id_pelanggan

    def get_tanggal(self):
        return self.__tanggal

    def get_metode_pengambilan(self):
        return self.__metode_pengambilan

    def get_metode_pembayaran(self):
        return self.__metode_pembayaran

    def get_alamat(self):
        return self.__alamat

    def get_wilayah(self):
        return self.__wilayah

    def get_ongkir(self):
        return self.__ongkir

    def get_total_harga(self):
        return self.__total_harga

    def get_status_transaksi(self):
        return self.__status_transaksi

    # ---------- setter ----------
    def set_id_transaksi(self, id_transaksi):
        self.__id_transaksi = id_transaksi

    def set_id_pelanggan(self, id_pelanggan):
        if id_pelanggan is None:
            raise ValueError("Pelanggan harus dipilih.")
        self.__id_pelanggan = id_pelanggan

    def set_tanggal(self, tanggal):
        if tanggal is None:
            raise ValueError("Tanggal dan jam transaksi harus diisi.")
        self.__tanggal = tanggal

    def set_metode_pengambilan(self, metode):
        if metode not in self.PENGAMBILAN:
            raise ValueError("Metode pengambilan harus Pick Up atau Diantar.")
        self.__metode_pengambilan = metode

    def set_metode_pembayaran(self, metode):
        if metode not in self.PEMBAYARAN:
            raise ValueError("Metode pembayaran tidak valid.")
        self.__metode_pembayaran = metode

    def set_alamat(self, alamat):
        alamat = (alamat or "").strip()
        self.__alamat = alamat if alamat else None

    def set_wilayah(self, wilayah):
        if wilayah is not None and wilayah not in self.ONGKIR:
            raise ValueError("Wilayah pengiriman tidak valid.")
        self.__wilayah = wilayah

    def set_ongkir(self, ongkir):
        self.__ongkir = ongkir

    def set_total_harga(self, total_harga):
        self.__total_harga = total_harga

    def set_status_transaksi(self, status):
        if status not in self.STATUS:
            raise ValueError("Status transaksi tidak valid.")
        self.__status_transaksi = status

    # ---------- aturan bisnis ----------
    @classmethod
    def status_untuk_pengambilan(cls, pengambilan):
        return cls.STATUS_DIANTAR if pengambilan == "Diantar" else cls.STATUS_PICKUP

    @classmethod
    def hitung_ongkir(cls, pengambilan, wilayah=None):
        if pengambilan != "Diantar":
            return 0
        if wilayah not in cls.ONGKIR:
            raise ValueError("Wilayah pengiriman wajib dipilih.")
        return cls.ONGKIR[wilayah]

    def _validasi_pesanan(self, items, nama_pelanggan=None):
        if nama_pelanggan is not None:
            if not nama_pelanggan.strip():
                raise ValueError("Nama pelanggan wajib diisi.")
        elif self.__id_pelanggan is None:
            raise ValueError("Pelanggan harus diisi.")

        if self.__metode_pengambilan not in self.PENGAMBILAN:
            raise ValueError("Metode pengambilan harus Pick Up atau Diantar.")
        if self.__metode_pembayaran not in self.PEMBAYARAN:
            raise ValueError("Metode pembayaran tidak valid.")

        status_valid = self.status_untuk_pengambilan(self.__metode_pengambilan)
        if self.__status_transaksi not in status_valid:
            raise ValueError(
                f"Status '{self.__status_transaksi}' tidak sesuai untuk metode {self.__metode_pengambilan}."
            )

        if self.__metode_pengambilan == "Diantar":
            if self.__wilayah not in self.ONGKIR:
                raise ValueError("Wilayah pengiriman wajib dipilih.")
            if not (self.__alamat and self.__alamat.strip()):
                raise ValueError("Alamat wajib diisi jika metode pengambilan Diantar.")
            self.__ongkir = self.ONGKIR[self.__wilayah]
        else:
            self.__alamat = None
            self.__wilayah = None
            self.__ongkir = 0

        if not items:
            raise ValueError("Pesanan harus memiliki minimal satu item.")
        for _, jumlah in items:
            if jumlah <= 0:
                raise ValueError("Jumlah setiap item harus lebih dari 0.")

    # ---------- CRUD & perilaku ----------
    def tambah(self, items, nama_pelanggan=None):
        """Menyimpan pelanggan baru (jika belum ada), transaksi, dan detail dalam satu transaksi DB."""
        self._validasi_pesanan(items, nama_pelanggan=nama_pelanggan)
        with Connection(autocommit=False) as db:
            try:
                if nama_pelanggan is not None:
                    alamat_pelanggan = self.__alamat if self.__metode_pengambilan == "Diantar" else None
                    self.__id_pelanggan = Pelanggan.cari_atau_buat_dalam_transaksi(
                        db, nama_pelanggan, alamat_pelanggan
                    )

                detail_siap = []
                subtotal_menu = 0
                for id_menu, jumlah in items:
                    baris_menu = db.fetch_one(
                        "SELECT harga FROM menu WHERE id_menu = %s",
                        (id_menu,),
                    )
                    if not baris_menu:
                        raise ValueError("Menu yang dipilih tidak ditemukan.")
                    harga = baris_menu[0]
                    subtotal = harga * jumlah
                    subtotal_menu += subtotal
                    detail_siap.append((id_menu, jumlah, harga, subtotal))

                self.__ongkir = self.hitung_ongkir(self.__metode_pengambilan, self.__wilayah)
                self.__total_harga = subtotal_menu + self.__ongkir
                self.__id_transaksi = db.execute(
                    "INSERT INTO transaksi "
                    "(id_pelanggan, tanggal, metode_pengambilan, metode_pembayaran, "
                    "alamat, wilayah, ongkir, total_harga, status_transaksi) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (
                        self.__id_pelanggan,
                        self.__tanggal,
                        self.__metode_pengambilan,
                        self.__metode_pembayaran,
                        self.__alamat,
                        self.__wilayah,
                        self.__ongkir,
                        self.__total_harga,
                        self.__status_transaksi,
                    ),
                )
                for id_menu, jumlah, harga, subtotal in detail_siap:
                    db.execute(
                        "INSERT INTO detail_transaksi "
                        "(id_transaksi, id_menu, jumlah, harga, subtotal) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (self.__id_transaksi, id_menu, jumlah, harga, subtotal),
                    )
                db.commit()
            except Exception:
                db.rollback()
                raise

    def ubah(self, items, nama_pelanggan=None):
        """Mengubah transaksi, relasi pelanggan (jika nama diganti), dan detail dalam satu transaksi DB."""
        if not self.__id_transaksi:
            raise ValueError("ID transaksi tidak valid.")
        self._validasi_pesanan(items, nama_pelanggan=nama_pelanggan)
        with Connection(autocommit=False) as db:
            try:
                if nama_pelanggan is not None:
                    alamat_pelanggan = self.__alamat if self.__metode_pengambilan == "Diantar" else None
                    self.__id_pelanggan = Pelanggan.cari_atau_buat_dalam_transaksi(
                        db, nama_pelanggan, alamat_pelanggan
                    )

                detail_lama = db.fetch_all(
                    "SELECT id_menu, harga FROM detail_transaksi WHERE id_transaksi = %s",
                    (self.__id_transaksi,),
                )
                harga_lama = {id_menu: harga for id_menu, harga in detail_lama}

                detail_siap = []
                subtotal_menu = 0
                for id_menu, jumlah in items:
                    if id_menu in harga_lama:
                        harga = harga_lama[id_menu]
                    else:
                        baris_menu = db.fetch_one(
                            "SELECT harga FROM menu WHERE id_menu = %s",
                            (id_menu,),
                        )
                        if not baris_menu:
                            raise ValueError("Menu yang dipilih tidak ditemukan.")
                        harga = baris_menu[0]
                    subtotal = harga * jumlah
                    subtotal_menu += subtotal
                    detail_siap.append((id_menu, jumlah, harga, subtotal))

                self.__ongkir = self.hitung_ongkir(self.__metode_pengambilan, self.__wilayah)
                self.__total_harga = subtotal_menu + self.__ongkir
                db.execute(
                    "UPDATE transaksi SET id_pelanggan = %s, tanggal = %s, "
                    "metode_pengambilan = %s, metode_pembayaran = %s, alamat = %s, "
                    "wilayah = %s, ongkir = %s, total_harga = %s, status_transaksi = %s "
                    "WHERE id_transaksi = %s",
                    (
                        self.__id_pelanggan,
                        self.__tanggal,
                        self.__metode_pengambilan,
                        self.__metode_pembayaran,
                        self.__alamat,
                        self.__wilayah,
                        self.__ongkir,
                        self.__total_harga,
                        self.__status_transaksi,
                        self.__id_transaksi,
                    ),
                )
                db.execute(
                    "DELETE FROM detail_transaksi WHERE id_transaksi = %s",
                    (self.__id_transaksi,),
                )
                for id_menu, jumlah, harga, subtotal in detail_siap:
                    db.execute(
                        "INSERT INTO detail_transaksi "
                        "(id_transaksi, id_menu, jumlah, harga, subtotal) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (self.__id_transaksi, id_menu, jumlah, harga, subtotal),
                    )
                db.commit()
            except Exception:
                db.rollback()
                raise

    def hapus(self):
        """Menghapus detail transaksi lalu baris transaksi dalam satu transaksi database."""
        if not self.__id_transaksi:
            raise ValueError("ID transaksi tidak valid.")
        with Connection(autocommit=False) as db:
            try:
                db.execute(
                    "DELETE FROM detail_transaksi WHERE id_transaksi = %s",
                    (self.__id_transaksi,),
                )
                db.execute(
                    "DELETE FROM transaksi WHERE id_transaksi = %s",
                    (self.__id_transaksi,),
                )
                db.commit()
            except Exception:
                db.rollback()
                raise

    def ubah_status_transaksi(self):
        if self.__metode_pengambilan in self.PENGAMBILAN:
            if self.__status_transaksi not in self.status_untuk_pengambilan(self.__metode_pengambilan):
                raise ValueError(
                    f"Status '{self.__status_transaksi}' tidak sesuai untuk metode {self.__metode_pengambilan}."
                )
        with Connection() as db:
            db.execute(
                "UPDATE transaksi SET status_transaksi = %s WHERE id_transaksi = %s",
                (self.__status_transaksi, self.__id_transaksi),
            )

    @staticmethod
    def tampil_transaksi_relasi(keyword="", status="Semua", dari=None, sampai=None):
        """Transaksi digabung dengan tabel pelanggan, dengan filter kata kunci, status, dan tanggal."""
        sql = (
            "SELECT t.id_transaksi, p.nama, t.tanggal, t.metode_pengambilan, "
            "t.metode_pembayaran, t.alamat, t.ongkir, t.total_harga, t.status_transaksi "
            "FROM transaksi t JOIN pelanggan p ON p.id_pelanggan = t.id_pelanggan WHERE 1 = 1"
        )
        params = []
        if keyword:
            sql += " AND (p.nama LIKE %s OR CAST(t.id_transaksi AS CHAR) LIKE %s)"
            params += [f"%{keyword}%"] * 2
        if status and status != "Semua":
            sql += " AND t.status_transaksi = %s"
            params.append(status)
        if dari and sampai:
            sql += " AND DATE(t.tanggal) BETWEEN %s AND %s"
            params += [dari.isoformat(), sampai.isoformat()]
        sql += " ORDER BY t.tanggal DESC, t.id_transaksi DESC"
        with Connection() as db:
            return db.fetch_all(sql, params)

    @staticmethod
    def ambil_transaksi(id_transaksi):
        with Connection() as db:
            b = db.fetch_one(
                "SELECT id_transaksi, id_pelanggan, tanggal, metode_pengambilan, metode_pembayaran, "
                "alamat, wilayah, ongkir, total_harga, status_transaksi FROM transaksi WHERE id_transaksi = %s",
                (id_transaksi,),
            )
        return Transaksi(*b) if b else None
