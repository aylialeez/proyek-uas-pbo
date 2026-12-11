from model.connectiondb import Connection


class Menu:
    KETERANGAN = ("Tersedia", "Habis")

    def __init__(self, id_menu=None, id_kategori=None, nama_menu="", harga=0,
                 keterangan="Tersedia", ukuran_ml=None):
        self.__id_menu = id_menu
        self.__id_kategori = id_kategori
        self.__nama_menu = nama_menu
        self.__harga = harga
        self.__keterangan = keterangan
        self.__ukuran_ml = ukuran_ml

    # ---------- getter ----------
    def get_id_menu(self):
        return self.__id_menu

    def get_id_kategori(self):
        return self.__id_kategori

    def get_nama_menu(self):
        return self.__nama_menu

    def get_harga(self):
        return self.__harga

    def get_keterangan(self):
        return self.__keterangan

    def get_ukuran_ml(self):
        return self.__ukuran_ml

    # ---------- setter ----------
    def set_id_menu(self, id_menu):
        self.__id_menu = id_menu

    def set_id_kategori(self, id_kategori):
        if id_kategori is None:
            raise ValueError("Kategori harus dipilih.")
        self.__id_kategori = id_kategori

    def set_nama_menu(self, nama):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama menu tidak boleh kosong.")
        self.__nama_menu = nama

    def set_harga(self, harga):
        if harga <= 0:
            raise ValueError("Harga harus lebih dari 0.")
        self.__harga = harga

    def set_keterangan(self, keterangan):
        if keterangan not in self.KETERANGAN:
            raise ValueError("Keterangan harus Tersedia atau Habis.")
        self.__keterangan = keterangan

    def set_ukuran_ml(self, ukuran):
        if ukuran < 0:
            raise ValueError("Ukuran tidak boleh negatif.")
        self.__ukuran_ml = ukuran if ukuran > 0 else None   # 0 disimpan sebagai NULL (misalnya bubur)

    # ---------- CRUD ----------
    def tambah_menu(self):
        with Connection() as db:
            self.__id_menu = db.execute(
                "INSERT INTO menu (nama_menu, harga, keterangan, ukuran_ml, id_kategori) "
                "VALUES (%s, %s, %s, %s, %s)",
                (self.__nama_menu, self.__harga, self.__keterangan,
                 self.__ukuran_ml, self.__id_kategori),
            )

    def ubah_menu(self):
        with Connection() as db:
            db.execute(
                "UPDATE menu SET nama_menu = %s, harga = %s, keterangan = %s, "
                "ukuran_ml = %s, id_kategori = %s WHERE id_menu = %s",
                (self.__nama_menu, self.__harga, self.__keterangan,
                 self.__ukuran_ml, self.__id_kategori, self.__id_menu),
            )

    def hapus_menu(self):
        with Connection() as db:
            db.execute("DELETE FROM menu WHERE id_menu = %s", (self.__id_menu,))

    @staticmethod
    def tampil_menu_relasi(keyword=""):
        """Menu digabung dengan nama kategorinya (data relasi)."""
        like = f"%{keyword}%"
        with Connection() as db:
            return db.fetch_all(
                "SELECT m.id_menu, m.nama_menu, k.nama_kategori, m.harga, m.keterangan, m.ukuran_ml "
                "FROM menu m JOIN kategori k ON k.id_kategori = m.id_kategori "
                "WHERE m.nama_menu LIKE %s OR k.nama_kategori LIKE %s ORDER BY m.id_menu",
                (like, like),
            )

    @staticmethod
    def tampil_menu_tersedia():
        """Daftar menu berstatus Tersedia untuk pilihan input pesanan."""
        with Connection() as db:
            return db.fetch_all(
                "SELECT id_menu, nama_menu, harga FROM menu "
                "WHERE keterangan = 'Tersedia' ORDER BY id_menu"
            )

    @staticmethod
    def ambil_menu(id_menu):
        with Connection() as db:
            b = db.fetch_one(
                "SELECT id_menu, id_kategori, nama_menu, harga, keterangan, ukuran_ml "
                "FROM menu WHERE id_menu = %s",
                (id_menu,),
            )
        return Menu(*b) if b else None