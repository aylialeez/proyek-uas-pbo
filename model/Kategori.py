from model.connectiondb import Connection


class Kategori:
    def __init__(self, id_kategori=None, nama_kategori=""):
        self.__id_kategori = id_kategori
        self.__nama_kategori = nama_kategori

    # ---------- getter ----------
    def get_id_kategori(self):
        return self.__id_kategori

    def get_nama_kategori(self):
        return self.__nama_kategori

    # ---------- setter ----------
    def set_id_kategori(self, id_kategori):
        self.__id_kategori = id_kategori

    def set_nama_kategori(self, nama):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama kategori tidak boleh kosong.")
        self.__nama_kategori = nama

    # ---------- CRUD ----------
    def tambah_kategori(self):
        with Connection() as db:
            self.__id_kategori = db.execute(
                "INSERT INTO kategori (nama_kategori) VALUES (%s)", (self.__nama_kategori,)
            )

    def ubah_kategori(self):
        with Connection() as db:
            db.execute(
                "UPDATE kategori SET nama_kategori = %s WHERE id_kategori = %s",
                (self.__nama_kategori, self.__id_kategori),
            )

    def hapus_kategori(self):
        with Connection() as db:
            db.execute("DELETE FROM kategori WHERE id_kategori = %s", (self.__id_kategori,))

    @staticmethod
    def tampil_semua_kategori(keyword=""):
        with Connection() as db:
            return db.fetch_all(
                "SELECT id_kategori, nama_kategori FROM kategori "
                "WHERE nama_kategori LIKE %s ORDER BY id_kategori",
                (f"%{keyword}%",),
            )

    @staticmethod
    def ambil_kategori(id_kategori):
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT id_kategori, nama_kategori FROM kategori WHERE id_kategori = %s",
                (id_kategori,),
            )
        return Kategori(*baris) if baris else None