from controller.base_dashboard import BaseDashboard
from model.kategori import Kategori
from ui.ui_dashboard_kategori import Ui_DashboardKategori


class KategoriController(BaseDashboard):
    def __init__(self, navigator):
        super().__init__(navigator)
        self.ui = Ui_DashboardKategori()
        self.ui.setupUi(self)
        self.pasang_sidebar()

        self.ui.btnTambah.clicked.connect(self.tambah)
        self.ui.btnUbah.clicked.connect(self.ubah)
        self.ui.btnHapus.clicked.connect(self.hapus)
        self.ui.btnBersihkan.clicked.connect(self.bersihkan)
        self.ui.txtCari.textChanged.connect(self.muat_tabel)
        self.ui.tblKategori.itemSelectionChanged.connect(self.pilih_baris)

        self.muat_tabel()

    def muat_tabel(self, _=None):
        def aksi():
            baris = Kategori.tampil_semua_kategori(self.ui.txtCari.text())
            self.isi_tabel(self.ui.tblKategori, baris)
        self.jalankan(aksi)

    def pilih_baris(self):
        r = self.baris_terpilih(self.ui.tblKategori)
        if r < 0:
            return
        self.ui.txtIdKategori.setText(self.ui.tblKategori.item(r, 0).text())
        self.ui.txtNamaKategori.setText(self.ui.tblKategori.item(r, 1).text())

    def bersihkan(self):
        self.ui.txtIdKategori.clear()
        self.ui.txtNamaKategori.clear()
        self.ui.tblKategori.clearSelection()

    def tambah(self):
        def aksi():
            kategori = Kategori()
            kategori.set_nama_kategori(self.ui.txtNamaKategori.text())
            kategori.tambah_kategori()
            self.info("Kategori berhasil ditambahkan.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def ubah(self):
        if not self.ui.txtIdKategori.text():
            self.peringatan("Pilih kategori pada tabel terlebih dahulu.")
            return

        def aksi():
            kategori = Kategori(int(self.ui.txtIdKategori.text()))
            kategori.set_nama_kategori(self.ui.txtNamaKategori.text())
            kategori.ubah_kategori()
            self.info("Kategori berhasil diubah.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def hapus(self):
        if not self.ui.txtIdKategori.text():
            self.peringatan("Pilih kategori pada tabel terlebih dahulu.")
            return
        if not self.konfirmasi("Hapus Kategori", "Yakin ingin menghapus kategori ini?"):
            return

        def aksi():
            Kategori(int(self.ui.txtIdKategori.text())).hapus_kategori()
            self.info("Kategori berhasil dihapus.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)