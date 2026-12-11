from controller.base_dashboard import BaseDashboard
from model.user import Pelanggan
from ui.ui_dashboard_data_pelanggan import Ui_DashboardDataPelanggan


class PelangganController(BaseDashboard):
    def __init__(self, navigator):
        super().__init__(navigator)
        self.ui = Ui_DashboardDataPelanggan()
        self.ui.setupUi(self)
        self.pasang_sidebar()

        self.ui.btnTambah.clicked.connect(self.tambah)
        self.ui.btnUbah.clicked.connect(self.ubah)
        self.ui.btnHapus.clicked.connect(self.hapus)
        self.ui.btnBersihkan.clicked.connect(self.bersihkan)
        self.ui.txtCari.textChanged.connect(self.muat_tabel)
        self.ui.tblPelanggan.itemSelectionChanged.connect(self.pilih_baris)

        self.muat_tabel()

    def muat_tabel(self, _=None):
        def aksi():
            baris = Pelanggan.tampil_semua_pelanggan(self.ui.txtCari.text())
            self.isi_tabel(self.ui.tblPelanggan, baris, {
                2: lambda v: "-" if not v else str(v),
                3: lambda v: "-" if not v else str(v),
            })
        self.jalankan(aksi)

    def pilih_baris(self):
        r = self.baris_terpilih(self.ui.tblPelanggan)
        if r < 0:
            return
        pelanggan = Pelanggan.ambil_pelanggan(int(self.ui.tblPelanggan.item(r, 0).text()))
        if pelanggan is None:
            return
        self.ui.txtIdPelanggan.setText(str(pelanggan.get_id_pelanggan()))
        self.ui.txtNama.setText(pelanggan.get_nama())
        self.ui.txtNoHp.setText(pelanggan.get_no_hp() or "")
        self.ui.txtAlamat.setText(pelanggan.get_alamat() or "")

    def bersihkan(self):
        self.ui.txtIdPelanggan.clear()
        self.ui.txtNama.clear()
        self.ui.txtNoHp.clear()
        self.ui.txtAlamat.clear()
        self.ui.tblPelanggan.clearSelection()

    def ambil_form(self):
        pelanggan = Pelanggan()
        pelanggan.set_nama(self.ui.txtNama.text())
        pelanggan.set_no_hp(self.ui.txtNoHp.text())
        pelanggan.set_alamat(self.ui.txtAlamat.text())
        return pelanggan

    def tambah(self):
        def aksi():
            self.ambil_form().tambah_pelanggan()
            self.info("Pelanggan berhasil ditambahkan.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def ubah(self):
        if not self.ui.txtIdPelanggan.text():
            self.peringatan("Pilih pelanggan pada tabel terlebih dahulu.")
            return

        def aksi():
            pelanggan = self.ambil_form()
            pelanggan.set_id_pelanggan(int(self.ui.txtIdPelanggan.text()))
            pelanggan.ubah_pelanggan()
            self.info("Pelanggan berhasil diubah.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def hapus(self):
        if not self.ui.txtIdPelanggan.text():
            self.peringatan("Pilih pelanggan pada tabel terlebih dahulu.")
            return
        nama = self.ui.txtNama.text()
        if not self.konfirmasi("Hapus Pelanggan", f"Yakin ingin menghapus pelanggan '{nama}'?"):
            return

        def aksi():
            Pelanggan(id_pelanggan=int(self.ui.txtIdPelanggan.text())).hapus_pelanggan()
            self.info("Pelanggan berhasil dihapus.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)
