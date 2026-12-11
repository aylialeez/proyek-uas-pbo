from model.sesi import Sesi


class Navigator:
    """Mengatur perpindahan antar jendela (satu jendela aktif pada satu waktu)."""

    def __init__(self):
        self.__jendela = None

    def tampil(self, nama):
        # guard: semua halaman selain login hanya untuk admin yang sudah login
        if nama != "login" and not Sesi.adalah_admin():
            nama = "login"

        # import di sini supaya tidak terjadi import melingkar
        if nama == "login":
            from controller.login import LoginController as Kelas
        elif nama == "menu":
            from controller.menu import MenuController as Kelas
        elif nama == "kategori":
            from controller.kategori import KategoriController as Kelas
        elif nama == "transaksi":
            from controller.transaksi import TransaksiController as Kelas
        elif nama == "admin":
            from controller.admin import AdminController as Kelas
        elif nama == "pelanggan":
            from controller.pelanggan import PelangganController as Kelas
        else:
            raise ValueError(f"Halaman tidak dikenal: {nama}")

        baru = Kelas(self)
        lama = self.__jendela
        if lama is not None:
            baru.resize(lama.size())
            baru.move(lama.pos())
        baru.show()
        if lama is not None:
            lama.close()
        self.__jendela = baru