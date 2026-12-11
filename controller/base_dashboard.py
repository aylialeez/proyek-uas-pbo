from PyQt5.QtWidgets import QMainWindow, QMessageBox, QTableWidgetItem
from mysql.connector import Error

from model.sesi import Sesi


def rupiah(nilai):
    return "Rp " + f"{int(nilai):,}".replace(",", ".")


class BaseDashboard(QMainWindow):
    """Superclass semua halaman admin: sidebar, logout, pesan, dan pengisian tabel."""

    def __init__(self, navigator):
        super().__init__()
        self._navigator = navigator

    # ---------- sidebar ----------
    def pasang_sidebar(self):
        ui = self.ui
        user = Sesi.get_user_aktif()
        ui.lblUser.setText(f"Login sebagai: {user.get_username()}")
        ui.btnMenu.clicked.connect(lambda: self._navigator.tampil("menu"))
        ui.btnKategori.clicked.connect(lambda: self._navigator.tampil("kategori"))
        ui.btnTransaksi.clicked.connect(lambda: self._navigator.tampil("transaksi"))
        ui.btnDataAdmin.clicked.connect(lambda: self._navigator.tampil("admin"))
        ui.btnDataPelanggan.clicked.connect(lambda: self._navigator.tampil("pelanggan"))
        ui.btnLogout.clicked.connect(self.logout)

    def logout(self):
        if self.konfirmasi("Logout", "Yakin ingin keluar?"):
            Sesi.logout()
            self._navigator.tampil("login")

    # ---------- pesan ----------
    def info(self, pesan):
        QMessageBox.information(self, "Informasi", pesan)

    def peringatan(self, pesan):
        QMessageBox.warning(self, "Peringatan", pesan)

    def konfirmasi(self, judul, pesan):
        jawab = QMessageBox.question(self, judul, pesan, QMessageBox.Yes | QMessageBox.No)
        return jawab == QMessageBox.Yes

    def tampil_error_db(self, e):
        if getattr(e, "errno", None) == 1451:
            self.peringatan("Data tidak bisa dihapus karena masih dipakai oleh data lain.")
        elif getattr(e, "errno", None) == 1062:
            self.peringatan("Data tersebut sudah ada.")
        else:
            self.peringatan(f"Terjadi kesalahan database:\n{e}")

    def jalankan(self, aksi):
        """Menjalankan aksi dan menangani ValueError (validasi) serta error database."""
        try:
            return aksi()
        except ValueError as e:
            self.peringatan(str(e))
        except Error as e:
            self.tampil_error_db(e)
        return None

    # ---------- tabel ----------
    def isi_tabel(self, tabel, baris, pemformat=None):
        pemformat = pemformat or {}
        tabel.setRowCount(0)
        for r, data in enumerate(baris):
            tabel.insertRow(r)
            for c, nilai in enumerate(data):
                if c in pemformat:
                    teks = pemformat[c](nilai)
                else:
                    teks = "" if nilai is None else str(nilai)
                tabel.setItem(r, c, QTableWidgetItem(teks))

    def baris_terpilih(self, tabel):
        """Mengembalikan nomor baris yang dipilih, atau -1 jika tidak ada."""
        if not tabel.selectedItems():
            return -1
        return tabel.currentRow()