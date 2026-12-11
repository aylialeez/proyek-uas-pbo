from PyQt5.QtCore import QDateTime
from PyQt5.QtWidgets import QDialog, QMessageBox, QSpinBox, QTableWidgetItem
from mysql.connector import Error

from controller.base_dashboard import rupiah
from model.detail_transaksi import DetailTransaksi
from model.menu import Menu
from model.transaksi import Transaksi
from model.user import Pelanggan
from ui.ui_dialog_tambah_pesanan import Ui_DialogTambahPesanan


class TambahPesananDialog(QDialog):
    """Dialog modal untuk menambah pesanan manual atau mengubah isi pesanan."""

    def __init__(self, parent=None, id_transaksi=None):
        super().__init__(parent)
        self.ui = Ui_DialogTambahPesanan()
        self.ui.setupUi(self)
        self.ui.spnJumlah.setGroupSeparatorShown(True)

        self.__id_transaksi = id_transaksi
        self.__menu_map = {}      # id_menu -> (nama_menu, harga)
        self.__harga_awal = {}    # id_menu -> harga satuan lama saat pesanan dibuat
        self.__items = []         # list of dict: id_menu, nama_menu, jumlah, harga

        self.ui.cmbPengambilan.currentTextChanged.connect(self.atur_status_alamat)
        self.ui.btnTambahItem.clicked.connect(self.tambah_item)
        self.ui.btnHapusItem.clicked.connect(self.hapus_item)
        self.ui.btnSimpan.clicked.connect(self.simpan)
        self.ui.btnBatal.clicked.connect(self.reject)

        self.muat_pilihan()
        self.atur_status_alamat(self.ui.cmbPengambilan.currentText())

        if self.__id_transaksi is not None:
            self.setWindowTitle("Ubah Pesanan")
            self.ui.lblTitle.setText("Ubah Pesanan")
            self.ui.lblSubtitle.setText("Perbarui data pesanan dan daftar item")
            self.ui.btnSimpan.setText("Simpan Perubahan")
            self.muat_pesanan_lama()

    # ---------- inisialisasi data ----------
    def muat_pilihan(self):
        try:
            self.ui.cmbPelanggan.clear()
            self.ui.cmbPelanggan.addItem("-- pilih pelanggan --", None)
            for id_pelanggan, nama, _, _ in Pelanggan.tampil_semua_pelanggan():
                self.ui.cmbPelanggan.addItem(nama, id_pelanggan)

            self.ui.cmbMenu.clear()
            self.ui.cmbMenu.addItem("-- pilih menu --", None)
            self.__menu_map.clear()
            for id_menu, nama_menu, harga in Menu.tampil_menu_tersedia():
                self.__menu_map[id_menu] = (nama_menu, harga)
                self.ui.cmbMenu.addItem(f"{nama_menu} ({rupiah(harga)})", id_menu)

            self.ui.dtTanggal.setDateTime(QDateTime.currentDateTime())
        except Error as e:
            QMessageBox.warning(self, "Peringatan", f"Gagal memuat data:\n{e}")

    def muat_pesanan_lama(self):
        try:
            transaksi = Transaksi.ambil_transaksi(self.__id_transaksi)
            if transaksi is None:
                QMessageBox.warning(self, "Peringatan", "Data transaksi tidak ditemukan.")
                self.reject()
                return

            idx = self.ui.cmbPelanggan.findData(transaksi.get_id_pelanggan())
            if idx >= 0:
                self.ui.cmbPelanggan.setCurrentIndex(idx)

            tanggal = transaksi.get_tanggal()
            if hasattr(tanggal, "strftime"):
                qt_dt = QDateTime.fromString(tanggal.strftime("%Y-%m-%d %H:%M:%S"), "yyyy-MM-dd HH:mm:ss")
                if qt_dt.isValid():
                    self.ui.dtTanggal.setDateTime(qt_dt)

            self.ui.cmbPengambilan.setCurrentText(transaksi.get_metode_pengambilan())
            self.ui.cmbPembayaran.setCurrentText(transaksi.get_metode_pembayaran())
            self.ui.txtAlamat.setPlainText(transaksi.get_alamat() or "")
            self.ui.cmbStatus.setCurrentText(transaksi.get_status_transaksi())

            self.__items.clear()
            self.__harga_awal.clear()
            for _, id_menu, nama_menu, jumlah, harga, _ in DetailTransaksi.untuk_transaksi(self.__id_transaksi):
                self.__harga_awal[id_menu] = harga
                self.__items.append({
                    "id_menu": id_menu,
                    "nama_menu": nama_menu,
                    "jumlah": int(jumlah),
                    "harga": harga,
                })
            self.render_tabel_item()
        except Error as e:
            QMessageBox.warning(self, "Peringatan", f"Gagal memuat detail transaksi:\n{e}")

    # ---------- pengaturan form & item ----------
    def atur_status_alamat(self, metode):
        diantar = metode == "Diantar"
        self.ui.txtAlamat.setEnabled(diantar)
        if diantar:
            self.ui.txtAlamat.setPlaceholderText("Isi alamat pengiriman...")
        else:
            self.ui.txtAlamat.setPlaceholderText("Alamat tidak diperlukan untuk Pick Up")

    def cari_baris_menu(self, id_menu):
        for idx, item in enumerate(self.__items):
            if item["id_menu"] == id_menu:
                return idx
        return -1

    def buat_spinbox_jumlah(self, id_menu, nilai):
        spn = QSpinBox(self.ui.tblItem)
        spn.setMinimum(1)
        spn.setMaximum(9999)
        spn.setValue(nilai)
        spn.setGroupSeparatorShown(True)
        spn.valueChanged.connect(lambda val, m=id_menu: self.ubah_jumlah_item(m, val))
        return spn

    def render_tabel_item(self):
        tabel = self.ui.tblItem
        tabel.setRowCount(0)
        for r, item in enumerate(self.__items):
            tabel.insertRow(r)
            tabel.setItem(r, 0, QTableWidgetItem(item["nama_menu"]))
            tabel.setCellWidget(r, 1, self.buat_spinbox_jumlah(item["id_menu"], item["jumlah"]))
            tabel.setItem(r, 2, QTableWidgetItem(rupiah(item["harga"])))
            tabel.setItem(r, 3, QTableWidgetItem(rupiah(item["jumlah"] * item["harga"])))
        self.perbarui_total()

    def ubah_jumlah_item(self, id_menu, jumlah_baru):
        r = self.cari_baris_menu(id_menu)
        if r < 0:
            return
        self.__items[r]["jumlah"] = jumlah_baru
        subtotal = jumlah_baru * self.__items[r]["harga"]
        self.ui.tblItem.setItem(r, 3, QTableWidgetItem(rupiah(subtotal)))
        self.perbarui_total()

    def perbarui_total(self):
        total = sum(item["jumlah"] * item["harga"] for item in self.__items)
        self.ui.lblTotal.setText("Total: " + rupiah(total))

    def tambah_item(self):
        id_menu = self.ui.cmbMenu.currentData()
        if id_menu is None:
            QMessageBox.warning(self, "Peringatan", "Pilih menu terlebih dahulu.")
            return
        jumlah = self.ui.spnJumlah.value()
        nama_menu, harga_sekarang = self.__menu_map[id_menu]

        r = self.cari_baris_menu(id_menu)
        if r >= 0:
            jumlah_baru = self.__items[r]["jumlah"] + jumlah
            spn = self.ui.tblItem.cellWidget(r, 1)
            if spn is not None:
                spn.setValue(jumlah_baru)
            else:
                self.__items[r]["jumlah"] = jumlah_baru
                self.render_tabel_item()
        else:
            harga = self.__harga_awal.get(id_menu, harga_sekarang)
            self.__items.append({
                "id_menu": id_menu,
                "nama_menu": nama_menu,
                "jumlah": jumlah,
                "harga": harga,
            })
            self.render_tabel_item()

        self.ui.spnJumlah.setValue(1)

    def hapus_item(self):
        r = self.ui.tblItem.currentRow()
        if r < 0 or r >= len(self.__items):
            QMessageBox.warning(self, "Peringatan", "Pilih item pada tabel terlebih dahulu.")
            return
        del self.__items[r]
        self.ui.tblItem.removeRow(r)
        self.perbarui_total()

    # ---------- simpan ----------
    def simpan(self):
        id_pelanggan = self.ui.cmbPelanggan.currentData()
        if id_pelanggan is None:
            QMessageBox.warning(self, "Peringatan", "Pelanggan harus dipilih.")
            return
        if not self.__items:
            QMessageBox.warning(self, "Peringatan", "Tambahkan minimal satu item pesanan.")
            return

        pengambilan = self.ui.cmbPengambilan.currentText()
        alamat = self.ui.txtAlamat.toPlainText().strip()
        if pengambilan == "Diantar" and not alamat:
            QMessageBox.warning(self, "Peringatan", "Alamat wajib diisi jika pengambilan Diantar.")
            return

        transaksi = Transaksi()
        try:
            transaksi.set_id_pelanggan(id_pelanggan)
            transaksi.set_tanggal(self.ui.dtTanggal.dateTime().toPyDateTime())
            transaksi.set_metode_pengambilan(pengambilan)
            transaksi.set_metode_pembayaran(self.ui.cmbPembayaran.currentText())
            transaksi.set_alamat(alamat if pengambilan == "Diantar" else None)
            transaksi.set_status_transaksi(self.ui.cmbStatus.currentText())

            items = [(item["id_menu"], item["jumlah"]) for item in self.__items]
            if self.__id_transaksi is None:
                transaksi.tambah(items)
                QMessageBox.information(self, "Informasi", "Pesanan berhasil ditambahkan.")
            else:
                transaksi.set_id_transaksi(self.__id_transaksi)
                transaksi.ubah(items)
                QMessageBox.information(self, "Informasi", "Pesanan berhasil diubah.")
            self.accept()
        except ValueError as e:
            QMessageBox.warning(self, "Peringatan", str(e))
        except Error as e:
            QMessageBox.warning(self, "Peringatan", f"Terjadi kesalahan database:\n{e}")
