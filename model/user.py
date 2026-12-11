import hashlib

from model.connectiondb import Connection


class User:
    """Superclass pengguna. Semua atribut private, diakses lewat getter dan setter."""

    def __init__(self, nama=""):
        self.__nama = nama

    # ---------- getter ----------
    def get_nama(self):
        return self.__nama

    # ---------- setter ----------
    def set_nama(self, nama):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = nama

    # ---------- perilaku ----------
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def get_info_user(self):
        return self.__nama

    def punya_akses_admin(self):
        return False

    @classmethod
    def login(cls, username, password):
        """Login aplikasi desktop hanya melalui tabel admin."""
        return Admin.login(username, password)


class Admin(User):
    """Subclass: pengelola aplikasi desktop (tabel admin)."""

    def __init__(self, id_admin=None, nama="", username="", password=""):
        super().__init__(nama)
        self.__id_admin = id_admin
        self.__username = username
        self.__password = password      # berisi hash SHA-256

    # ---------- getter ----------
    def get_id_admin(self):
        return self.__id_admin

    def get_username(self):
        return self.__username

    def get_password(self):
        return self.__password

    # ---------- setter ----------
    def set_id_admin(self, id_admin):
        self.__id_admin = id_admin

    def set_username(self, username):
        username = username.strip()
        if not username:
            raise ValueError("Username tidak boleh kosong.")
        self.__username = username

    def set_password(self, password):
        if not password:
            raise ValueError("Password tidak boleh kosong.")
        self.__password = self.hash_password(password)

    # ---------- perilaku ----------
    def get_info_user(self):
        return f"Admin: {self.get_nama()}"

    def punya_akses_admin(self):
        return True

    @classmethod
    def login(cls, username, password):
        """Mengembalikan objek Admin jika cocok, jika tidak None."""
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT id_admin, nama, username, password FROM admin "
                "WHERE username = %s AND password = %s",
                (username, cls.hash_password(password)),
            )
        return cls(*baris) if baris else None

    # ---------- CRUD ----------
    def tambah_admin(self):
        with Connection() as db:
            self.__id_admin = db.execute(
                "INSERT INTO admin (nama, username, password) VALUES (%s, %s, %s)",
                (self.get_nama(), self.__username, self.__password),
            )

    def ubah_admin(self):
        """Password hanya diubah jika sudah diisi lewat set_password()."""
        with Connection() as db:
            if self.__password:
                db.execute(
                    "UPDATE admin SET nama = %s, username = %s, password = %s WHERE id_admin = %s",
                    (self.get_nama(), self.__username, self.__password, self.__id_admin),
                )
            else:
                db.execute(
                    "UPDATE admin SET nama = %s, username = %s WHERE id_admin = %s",
                    (self.get_nama(), self.__username, self.__id_admin),
                )

    def hapus_admin(self):
        with Connection() as db:
            db.execute("DELETE FROM admin WHERE id_admin = %s", (self.__id_admin,))

    @staticmethod
    def tampil_semua_admin(keyword=""):
        like = f"%{keyword}%"
        with Connection() as db:
            return db.fetch_all(
                "SELECT id_admin, nama, username, password FROM admin "
                "WHERE username LIKE %s OR nama LIKE %s ORDER BY id_admin",
                (like, like),
            )

    @staticmethod
    def ambil_admin(id_admin):
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT id_admin, nama, username, password FROM admin WHERE id_admin = %s",
                (id_admin,),
            )
        return Admin(*baris) if baris else None


class Pelanggan(User):
    """Subclass: pembeli/pelanggan (tabel pelanggan, tidak login ke aplikasi)."""

    def __init__(self, id_pelanggan=None, nama="", no_hp=None, alamat=None):
        super().__init__(nama)
        self.__id_pelanggan = id_pelanggan
        self.__no_hp = no_hp
        self.__alamat = alamat

    # ---------- getter ----------
    def get_id_pelanggan(self):
        return self.__id_pelanggan

    def get_no_hp(self):
        return self.__no_hp

    def get_alamat(self):
        return self.__alamat

    # ---------- setter ----------
    def set_id_pelanggan(self, id_pelanggan):
        self.__id_pelanggan = id_pelanggan

    def set_no_hp(self, no_hp):
        no_hp = (no_hp or "").strip()
        self.__no_hp = no_hp if no_hp else None

    def set_alamat(self, alamat):
        alamat = (alamat or "").strip()
        self.__alamat = alamat if alamat else None

    # ---------- perilaku ----------
    def get_info_user(self):
        return f"Pelanggan: {self.get_nama()}"

    def punya_akses_admin(self):
        return False

    def punya_transaksi(self):
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT COUNT(*) FROM transaksi WHERE id_pelanggan = %s",
                (self.__id_pelanggan,),
            )
        return bool(baris and baris[0] > 0)

    # ---------- CRUD ----------
    def tambah_pelanggan(self):
        with Connection() as db:
            self.__id_pelanggan = db.execute(
                "INSERT INTO pelanggan (nama, no_hp, alamat) VALUES (%s, %s, %s)",
                (self.get_nama(), self.__no_hp, self.__alamat),
            )

    def ubah_pelanggan(self):
        with Connection() as db:
            db.execute(
                "UPDATE pelanggan SET nama = %s, no_hp = %s, alamat = %s WHERE id_pelanggan = %s",
                (self.get_nama(), self.__no_hp, self.__alamat, self.__id_pelanggan),
            )

    def hapus_pelanggan(self):
        if self.punya_transaksi():
            raise ValueError("Pelanggan tidak bisa dihapus karena sudah memiliki data transaksi.")
        with Connection() as db:
            db.execute("DELETE FROM pelanggan WHERE id_pelanggan = %s", (self.__id_pelanggan,))

    @staticmethod
    def tampil_semua_pelanggan(keyword=""):
        like = f"%{keyword}%"
        with Connection() as db:
            return db.fetch_all(
                "SELECT id_pelanggan, nama, no_hp, alamat FROM pelanggan "
                "WHERE nama LIKE %s OR IFNULL(no_hp, '') LIKE %s OR IFNULL(alamat, '') LIKE %s "
                "ORDER BY id_pelanggan",
                (like, like, like),
            )

    @staticmethod
    def ambil_pelanggan(id_pelanggan):
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT id_pelanggan, nama, no_hp, alamat FROM pelanggan WHERE id_pelanggan = %s",
                (id_pelanggan,),
            )
        return Pelanggan(*baris) if baris else None

    @staticmethod
    def cari_atau_buat_dalam_transaksi(db, nama, alamat=None):
        """Cari pelanggan berdasarkan nama (case-insensitive); buat baru jika belum ada."""
        nama_bersih = (nama or "").strip()
        if not nama_bersih:
            raise ValueError("Nama pelanggan wajib diisi.")
        baris = db.fetch_one(
            "SELECT id_pelanggan FROM pelanggan WHERE LOWER(TRIM(nama)) = LOWER(%s) LIMIT 1",
            (nama_bersih,),
        )
        if baris:
            return baris[0]
        alamat_bersih = (alamat or "").strip() or None
        return db.execute(
            "INSERT INTO pelanggan (nama, no_hp, alamat) VALUES (%s, NULL, %s)",
            (nama_bersih, alamat_bersih),
        )
