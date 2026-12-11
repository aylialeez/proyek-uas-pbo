from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import QDialog

from controller.base_dashboard import BaseDashboard, rupiah
from controller.tambah_pesanan import TambahPesananDialog
from model.detail_transaksi import DetailTransaksi
from model.transaksi import Transaksi
from ui.ui_dashboard_transaksi import Ui_DashboardTransaksi


class TransaksiController(BaseDashboard):
    def __init__(self, navigator):
        super().__init__(navigator)
        self.ui = Ui_DashboardTransaksi()
        self.ui.setupUi(self)
        self.pasang_sidebar()

        self.__filter = {}      # kosong = tampilkan semua transaksi

        self.ui.btnTambahPesanan.clicked.connect(self.tambah_pesanan)
        self.ui.btnUbahPesanan.clicked.connect(self.ubah_pesanan)
        self.ui.btnHapusPesanan.clicked.connect(self.hapus_pesanan)
        self.ui.btnFilter.clicked.connect(self.terapkan_filter)
        self.ui.btnReset.clicked.connect(self.reset_filter)
        self.ui.txtCari.returnPressed.connect(self.terapkan_filter)
        self.ui.btnSimpanStatus.clicked.connect(self.simpan_status)
        self.ui.tblTransaksi.itemSelectionChanged.connect(self.pilih_baris)

        self.muat_tabel()

    # ---------- tabel transaksi ----------
    def muat_tabel(self):
        def aksi():
            baris = Transaksi.tampil_transaksi_relasi(**self.__filter)
            self.isi_tabel(self.ui.tblTransaksi, baris, {
                2: lambda v: v.strftime("%d-%m-%Y %H:%M") if hasattr(v, "strftime") else str(v),
                5: lambda v: "-" if not v else str(v),
                6: rupiah,
            })
            self.kosongkan_detail()
        self.jalankan(aksi)

    def terapkan_filter(self):
        self.__filter = {
            "keyword": self.ui.txtCari.text().strip(),
            "status": self.ui.cmbFilterStatus.currentText(),
            "dari": self.ui.dateDari.date().toPyDate(),
            "sampai": self.ui.dateSampai.date().toPyDate(),
        }
        if self.__filter["dari"] > self.__filter["sampai"]:
            self.peringatan("Tanggal 'Dari' tidak boleh lebih besar dari 'Sampai'.")
            return
        self.muat_tabel()

    def reset_filter(self):
        self.__filter = {}
        self.ui.txtCari.clear()
        self.ui.cmbFilterStatus.setCurrentIndex(0)
        self.ui.dateDari.setDate(QDate.currentDate())
        self.ui.dateSampai.setDate(QDate.currentDate())
        self.muat_tabel()

    # ---------- CRUD pesanan manual ----------
    def tambah_pesanan(self):
        dialog = TambahPesananDialog(parent=self)
        if dialog.exec_() == QDialog.Accepted:
            self.muat_tabel()

    def ubah_pesanan(self):
        r = self.baris_terpilih(self.ui.tblTransaksi)
        if r < 0:
            self.peringatan("Pilih transaksi pada tabel terlebih dahulu.")
            return
        id_transaksi = int(self.ui.tblTransaksi.item(r, 0).text())
        dialog = TambahPesananDialog(parent=self, id_transaksi=id_transaksi)
        if dialog.exec_() == QDialog.Accepted:
            self.muat_tabel()

    def hapus_pesanan(self):
        r = self.baris_terpilih(self.ui.tblTransaksi)
        if r < 0:
            self.peringatan("Pilih transaksi pada tabel terlebih dahulu.")
            return
        id_transaksi = int(self.ui.tblTransaksi.item(r, 0).text())
        nama_pelanggan = self.ui.tblTransaksi.item(r, 1).text()
        status = self.ui.tblTransaksi.item(r, 7).text()

        if status == "Selesai":
            pesan = (
                f"PERINGATAN: Transaksi #{id_transaksi} milik '{nama_pelanggan}' "
                f"sudah berstatus Selesai.\nMenghapus pesanan ini akan memengaruhi "
                f"catatan pembukuan!\n\nYakin ingin tetap menghapus pesanan ini?"
            )
        else:
            pesan = f"Yakin ingin menghapus transaksi #{id_transaksi} milik '{nama_pelanggan}'?"

        if not self.konfirmasi("Hapus Pesanan", pesan):
            return

        def aksi():
            Transaksi(id_transaksi=id_transaksi).hapus()
            self.info("Pesanan berhasil dihapus.")
            self.muat_tabel()
        self.jalankan(aksi)

    # ---------- detail ----------
    def kosongkan_detail(self):
        self.ui.tblDetail.setRowCount(0)
        self.ui.lblTotal.setText("Total: Rp 0")

    def pilih_baris(self):
        r = self.baris_terpilih(self.ui.tblTransaksi)
        if r < 0:
            return
        id_transaksi = int(self.ui.tblTransaksi.item(r, 0).text())

        def aksi():
            transaksi = Transaksi.ambil_transaksi(id_transaksi)
            detail = DetailTransaksi.tampil_detail_relasi(id_transaksi)
            self.isi_tabel(self.ui.tblDetail, detail, {3: rupiah, 4: rupiah})
            if transaksi is not None:
                self.ui.cmbStatus.setCurrentText(transaksi.get_status_transaksi())
                self.ui.lblTotal.setText("Total: " + rupiah(transaksi.get_total_harga()))
        self.jalankan(aksi)

    # ---------- ubah status ----------
    def simpan_status(self):
        r = self.baris_terpilih(self.ui.tblTransaksi)
        if r < 0:
            self.peringatan("Pilih transaksi pada tabel terlebih dahulu.")
            return
        id_transaksi = int(self.ui.tblTransaksi.item(r, 0).text())

        def aksi():
            transaksi = Transaksi.ambil_transaksi(id_transaksi)
            transaksi.set_status_transaksi(self.ui.cmbStatus.currentText())
            transaksi.ubah_status_transaksi()
            self.info("Status transaksi berhasil diubah.")
            self.muat_tabel()
            self.pilih_id(id_transaksi)
        self.jalankan(aksi)

    def pilih_id(self, id_transaksi):
        tabel = self.ui.tblTransaksi
        for r in range(tabel.rowCount()):
            if tabel.item(r, 0).text() == str(id_transaksi):
                tabel.selectRow(r)
                return
