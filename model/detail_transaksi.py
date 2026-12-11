from model.connectiondb import Connection


class DetailTransaksi:
    def __init__(self, id_detail=None, id_transaksi=None, id_menu=None,
                 jumlah=0, harga=0, subtotal=0):
        self.__id_detail = id_detail
        self.__id_transaksi = id_transaksi
        self.__id_menu = id_menu
        self.__jumlah = jumlah
        self.__harga = harga
        self.__subtotal = subtotal

    # ---------- getter ----------
    def get_id_detail(self):
        return self.__id_detail

    def get_id_transaksi(self):
        return self.__id_transaksi

    def get_id_menu(self):
        return self.__id_menu

    def get_jumlah(self):
        return self.__jumlah

    def get_harga(self):
        return self.__harga

    def get_subtotal(self):
        return self.__subtotal

    # ---------- setter ----------
    def set_jumlah(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        self.__jumlah = jumlah
        self.__subtotal = self.hitung_subtotal()

    def set_harga(self, harga):
        if harga < 0:
            raise ValueError("Harga tidak boleh negatif.")
        self.__harga = harga
        self.__subtotal = self.hitung_subtotal()

    # ---------- perilaku ----------
    def hitung_subtotal(self):
        return self.__jumlah * self.__harga

    @staticmethod
    def tampil_detail_relasi(id_transaksi):
        """Detail pesanan digabung dengan nama menu (data relasi)."""
        with Connection() as db:
            return db.fetch_all(
                "SELECT d.id_detail, m.nama_menu, d.jumlah, d.harga, d.subtotal "
                "FROM detail_transaksi d JOIN menu m ON m.id_menu = d.id_menu "
                "WHERE d.id_transaksi = %s ORDER BY d.id_detail",
                (id_transaksi,),
            )

    @staticmethod
    def untuk_transaksi(id_transaksi):
        """Mengambil detail pesanan beserta id_menu untuk mode ubah pesanan."""
        with Connection() as db:
            return db.fetch_all(
                "SELECT d.id_detail, d.id_menu, m.nama_menu, d.jumlah, d.harga, d.subtotal "
                "FROM detail_transaksi d JOIN menu m ON m.id_menu = d.id_menu "
                "WHERE d.id_transaksi = %s ORDER BY d.id_detail",
                (id_transaksi,),
            )
