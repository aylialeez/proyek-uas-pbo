class Sesi:
    """Menyimpan user yang sedang login (dipakai semua jendela)."""

    __user_aktif = None

    @classmethod
    def login(cls, user):
        cls.__user_aktif = user

    @classmethod
    def logout(cls):
        cls.__user_aktif = None

    @classmethod
    def get_user_aktif(cls):
        return cls.__user_aktif

    @classmethod
    def sudah_login(cls):
        return cls.__user_aktif is not None

    @classmethod
    def adalah_admin(cls):
        return cls.__user_aktif is not None and cls.__user_aktif.punya_akses_admin()