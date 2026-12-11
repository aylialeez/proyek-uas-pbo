from controller.base_dashboard import BaseDashboard
from model.sesi import Sesi
from model.user import Admin
from ui.ui_dashboard_data_admin import Ui_DashboardDataAdmin


class AdminController(BaseDashboard):
    def __init__(self, navigator):
        super().__init__(navigator)
        self.ui = Ui_DashboardDataAdmin()
        self.ui.setupUi(self)
        self.pasang_sidebar()

        self.ui.btnTambah.clicked.connect(self.tambah)
        self.ui.btnUbah.clicked.connect(self.ubah)
        self.ui.btnHapus.clicked.connect(self.hapus)
        self.ui.btnBersihkan.clicked.connect(self.bersihkan)
        self.ui.txtCari.textChanged.connect(self.muat_tabel)
        self.ui.tblAdmin.itemSelectionChanged.connect(self.pilih_baris)

        self.muat_tabel()

    def muat_tabel(self, _=None):
        def aksi():
            baris = Admin.tampil_semua_admin(self.ui.txtCari.text())
            self.isi_tabel(self.ui.tblAdmin, baris, {3: lambda v: "********"})
        self.jalankan(aksi)

    def pilih_baris(self):
        r = self.baris_terpilih(self.ui.tblAdmin)
        if r < 0:
            return
        admin = Admin.ambil_admin(int(self.ui.tblAdmin.item(r, 0).text()))
        if admin is None:
            return
        self.ui.txtIdAdmin.setText(str(admin.get_id_admin()))
        self.ui.txtNama.setText(admin.get_nama())
        self.ui.txtUsername.setText(admin.get_username())
        self.ui.txtPassword.clear()
        self.ui.txtPassword.setPlaceholderText("Kosongkan jika tidak diubah")

    def bersihkan(self):
        self.ui.txtIdAdmin.clear()
        self.ui.txtNama.clear()
        self.ui.txtUsername.clear()
        self.ui.txtPassword.clear()
        self.ui.txtPassword.setPlaceholderText("")
        self.ui.tblAdmin.clearSelection()

    def tambah(self):
        def aksi():
            admin = Admin()
            admin.set_nama(self.ui.txtNama.text())
            admin.set_username(self.ui.txtUsername.text())
            admin.set_password(self.ui.txtPassword.text())
            admin.tambah_admin()
            self.info("Admin berhasil ditambahkan.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def ubah(self):
        if not self.ui.txtIdAdmin.text():
            self.peringatan("Pilih admin pada tabel terlebih dahulu.")
            return

        def aksi():
            id_admin = int(self.ui.txtIdAdmin.text())
            admin = Admin()
            admin.set_id_admin(id_admin)
            admin.set_nama(self.ui.txtNama.text())
            admin.set_username(self.ui.txtUsername.text())
            if self.ui.txtPassword.text():
                admin.set_password(self.ui.txtPassword.text())
            admin.ubah_admin()
            if id_admin == Sesi.get_user_aktif().get_id_admin():
                Sesi.login(Admin.ambil_admin(id_admin))
                self.ui.lblUser.setText(f"Login sebagai: {Sesi.get_user_aktif().get_username()}")
            self.info("Admin berhasil diubah.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def hapus(self):
        if not self.ui.txtIdAdmin.text():
            self.peringatan("Pilih admin pada tabel terlebih dahulu.")
            return
        id_admin = int(self.ui.txtIdAdmin.text())
        if id_admin == Sesi.get_user_aktif().get_id_admin():
            self.peringatan("Akun yang sedang dipakai login tidak boleh dihapus.")
            return
        username = self.ui.txtUsername.text()
        if not self.konfirmasi("Hapus Admin", f"Yakin ingin menghapus admin '{username}'?"):
            return

        def aksi():
            Admin(id_admin=id_admin).hapus_admin()
            self.info("Admin berhasil dihapus.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)
