import hashlib

from model.connectiondb import Connection


class User:
    """Superclass akun. Semua atribut private, diakses lewat getter dan setter."""

    LEVEL = ("admin", "pelanggan")

    def __init__(self, username="", nama="", password="", level="pelanggan"):
        self.__username = username
        self.__nama = nama
        self.__password = password      # berisi hash SHA-256
        self.__level = level

    # ---------- getter ----------
    def get_username(self):
        return self.__username

    def get_nama(self):
        return self.__nama

    def get_password(self):
        return self.__password

    def get_level(self):
        return self.__level

    # ---------- setter ----------
    def set_username(self, username):
        username = username.strip()
        if not username:
            raise ValueError("Username tidak boleh kosong.")
        self.__username = username

    def set_nama(self, nama):
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = nama

    def set_password(self, password):
        if not password:
            raise ValueError("Password tidak boleh kosong.")
        self.__password = self.hash_password(password)

    def set_level(self, level):
        if level not in self.LEVEL:
            raise ValueError("Level harus admin atau pelanggan.")
        self.__level = level

    # ---------- perilaku ----------
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def get_info_user(self):
        return f"{self.__nama} ({self.__level})"

    def punya_akses_admin(self):
        return False

    @staticmethod
    def buat(username, nama, password, level):
        """Membuat objek Admin atau Pelanggan sesuai level."""
        kelas = Admin if level == "admin" else Pelanggan
        return kelas(username, nama, password, level)

    @classmethod
    def login(cls, username, password):
        """Mengembalikan objek Admin/Pelanggan jika cocok, jika tidak None."""
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT username, nama, password, level FROM user "
                "WHERE username = %s AND password = %s",
                (username, cls.hash_password(password)),
            )
        return cls.buat(*baris) if baris else None

    # ---------- CRUD ----------
    def tambah_user(self):
        with Connection() as db:
            db.execute(
                "INSERT INTO user (username, nama, password, level) VALUES (%s, %s, %s, %s)",
                (self.__username, self.__nama, self.__password, self.__level),
            )

    def ubah_user(self):
        """Password hanya diubah jika sudah diisi lewat set_password()."""
        with Connection() as db:
            if self.__password:
                db.execute(
                    "UPDATE user SET nama = %s, password = %s, level = %s WHERE username = %s",
                    (self.__nama, self.__password, self.__level, self.__username),
                )
            else:
                db.execute(
                    "UPDATE user SET nama = %s, level = %s WHERE username = %s",
                    (self.__nama, self.__level, self.__username),
                )

    def hapus_user(self):
        with Connection() as db:
            db.execute("DELETE FROM user WHERE username = %s", (self.__username,))

    @staticmethod
    def tampil_semua_user(keyword=""):
        like = f"%{keyword}%"
        with Connection() as db:
            return db.fetch_all(
                "SELECT username, nama, password, level FROM user "
                "WHERE username LIKE %s OR nama LIKE %s ORDER BY username",
                (like, like),
            )

    @staticmethod
    def ambil_user(username):
        with Connection() as db:
            baris = db.fetch_one(
                "SELECT username, nama, password, level FROM user WHERE username = %s",
                (username,),
            )
        return User.buat(*baris) if baris else None


class Admin(User):
    """Subclass: pemilik/pengelola, boleh masuk ke aplikasi desktop."""

    def get_info_user(self):
        return f"Admin: {self.get_nama()}"

    def punya_akses_admin(self):
        return True


class Pelanggan(User):
    """Subclass: pelanggan, tidak boleh masuk ke aplikasi desktop."""

    def get_info_user(self):
        return f"Pelanggan: {self.get_nama()}"

    def punya_akses_admin(self):
        return False