from controller.base_dashboard import BaseDashboard, rupiah
from model.kategori import Kategori
from model.menu import Menu
from ui.ui_dashboard_menu import Ui_DashboardMenu


class MenuController(BaseDashboard):
    def __init__(self, navigator):
        super().__init__(navigator)
        self.ui = Ui_DashboardMenu()
        self.ui.setupUi(self)
        self.pasang_sidebar()

        self.ui.btnTambah.clicked.connect(self.tambah)
        self.ui.btnUbah.clicked.connect(self.ubah)
        self.ui.btnHapus.clicked.connect(self.hapus)
        self.ui.btnBersihkan.clicked.connect(self.bersihkan)
        self.ui.txtCari.textChanged.connect(self.muat_tabel)
        self.ui.tblMenu.itemSelectionChanged.connect(self.pilih_baris)

        self.muat_kategori()
        self.muat_tabel()

    # ---------- data awal ----------
    def muat_kategori(self):
        """Mengisi ComboBox kategori dari tabel kategori (data relasi)."""
        def aksi():
            self.ui.cmbKategori.clear()
            self.ui.cmbKategori.addItem("-- pilih kategori --", None)
            for id_kategori, nama in Kategori.tampil_semua_kategori():
                self.ui.cmbKategori.addItem(nama, id_kategori)
        self.jalankan(aksi)

    def muat_tabel(self, _=None):
        def aksi():
            baris = Menu.tampil_menu_relasi(self.ui.txtCari.text())
            self.isi_tabel(self.ui.tblMenu, baris, {
                3: rupiah,
                5: lambda v: "-" if not v else str(v),
            })
        self.jalankan(aksi)

    # ---------- form ----------
    def ambil_form(self):
        menu = Menu()
        menu.set_nama_menu(self.ui.txtNamaMenu.text())
        menu.set_id_kategori(self.ui.cmbKategori.currentData())
        menu.set_harga(self.ui.spnHarga.value())
        menu.set_keterangan(self.ui.cmbKeterangan.currentText())
        menu.set_ukuran_ml(self.ui.spnUkuran.value())
        return menu

    def pilih_baris(self):
        r = self.baris_terpilih(self.ui.tblMenu)
        if r < 0:
            return
        menu = Menu.ambil_menu(int(self.ui.tblMenu.item(r, 0).text()))
        if menu is None:
            return
        self.ui.txtIdMenu.setText(str(menu.get_id_menu()))
        self.ui.txtNamaMenu.setText(menu.get_nama_menu())
        self.ui.cmbKategori.setCurrentIndex(self.ui.cmbKategori.findData(menu.get_id_kategori()))
        self.ui.spnHarga.setValue(float(menu.get_harga()))
        self.ui.cmbKeterangan.setCurrentText(menu.get_keterangan())
        self.ui.spnUkuran.setValue(menu.get_ukuran_ml() or 0)

    def bersihkan(self):
        self.ui.txtIdMenu.clear()
        self.ui.txtNamaMenu.clear()
        self.ui.cmbKategori.setCurrentIndex(0)
        self.ui.spnHarga.setValue(0)
        self.ui.cmbKeterangan.setCurrentIndex(0)
        self.ui.spnUkuran.setValue(0)
        self.ui.tblMenu.clearSelection()

    # ---------- CRUD ----------
    def tambah(self):
        def aksi():
            self.ambil_form().tambah_menu()
            self.info("Menu berhasil ditambahkan.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def ubah(self):
        if not self.ui.txtIdMenu.text():
            self.peringatan("Pilih menu pada tabel terlebih dahulu.")
            return

        def aksi():
            menu = self.ambil_form()
            menu.set_id_menu(int(self.ui.txtIdMenu.text()))
            menu.ubah_menu()
            self.info("Menu berhasil diubah.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def hapus(self):
        if not self.ui.txtIdMenu.text():
            self.peringatan("Pilih menu pada tabel terlebih dahulu.")
            return
        if not self.konfirmasi("Hapus Menu", "Yakin ingin menghapus menu ini?"):
            return

        def aksi():
            Menu(id_menu=int(self.ui.txtIdMenu.text())).hapus_menu()
            self.info("Menu berhasil dihapus.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)