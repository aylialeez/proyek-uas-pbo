from model.connectiondb import Connection


class Transaksi:
    STATUS = ("Menunggu Pembayaran", "Diproses", "Siap Diambil/Dikirim", "Selesai", "Dibatalkan")

    def __init__(self, id_transaksi=None, username="", tanggal=None, metode_pengambilan="",
                 metode_pembayaran="", alamat=None, total_harga=0,
                 status_transaksi="Menunggu Pembayaran"):
        self.__id_transaksi = id_transaksi
        self.__username = username
        self.__tanggal = tanggal
        self.__metode_pengambilan = metode_pengambilan
        self.__metode_pembayaran = metode_pembayaran
        self.__alamat = alamat
        self.__total_harga = total_harga
        self.__status_transaksi = status_transaksi

    # ---------- getter ----------
    def get_id_transaksi(self):
        return self.__id_transaksi

    def get_username(self):
        return self.__username

    def get_tanggal(self):
        return self.__tanggal

    def get_metode_pengambilan(self):
        return self.__metode_pengambilan

    def get_metode_pembayaran(self):
        return self.__metode_pembayaran

    def get_alamat(self):
        return self.__alamat

    def get_total_harga(self):
        return self.__total_harga

    def get_status_transaksi(self):
        return self.__status_transaksi

    # ---------- setter ----------
    def set_status_transaksi(self, status):
        if status not in self.STATUS:
            raise ValueError("Status transaksi tidak valid.")
        self.__status_transaksi = status

    def set_alamat(self, alamat):
        self.__alamat = alamat

    # ---------- perilaku ----------
    def ubah_status_transaksi(self):
        with Connection() as db:
            db.execute(
                "UPDATE transaksi SET status_transaksi = %s WHERE id_transaksi = %s",
                (self.__status_transaksi, self.__id_transaksi),
            )

    @staticmethod
    def tampil_transaksi_relasi(keyword="", status="Semua", dari=None, sampai=None):
        """Transaksi digabung dengan tabel user, dengan filter kata kunci, status, dan tanggal."""
        sql = (
            "SELECT t.id_transaksi, t.username, t.tanggal, t.metode_pengambilan, "
            "t.metode_pembayaran, t.alamat, t.total_harga, t.status_transaksi "
            "FROM transaksi t JOIN user u ON u.username = t.username WHERE 1 = 1"
        )
        params = []
        if keyword:
            sql += " AND (t.username LIKE %s OR u.nama LIKE %s OR CAST(t.id_transaksi AS CHAR) LIKE %s)"
            params += [f"%{keyword}%"] * 3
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
                "SELECT id_transaksi, username, tanggal, metode_pengambilan, metode_pembayaran, "
                "alamat, total_harga, status_transaksi FROM transaksi WHERE id_transaksi = %s",
                (id_transaksi,),
            )
        return Transaksi(*b) if b else None