from controller.base_dashboard import BaseDashboard
from model.sesi import Sesi
from model.user import User
from ui.ui_dashboard_data_user import Ui_DashboardDataUser


class UserController(BaseDashboard):
    def __init__(self, navigator):
        super().__init__(navigator)
        self.ui = Ui_DashboardDataUser()
        self.ui.setupUi(self)
        self.pasang_sidebar()

        self.ui.btnTambah.clicked.connect(self.tambah)
        self.ui.btnUbah.clicked.connect(self.ubah)
        self.ui.btnHapus.clicked.connect(self.hapus)
        self.ui.btnBersihkan.clicked.connect(self.bersihkan)
        self.ui.txtCari.textChanged.connect(self.muat_tabel)
        self.ui.tblUser.itemSelectionChanged.connect(self.pilih_baris)

        self.muat_tabel()

    def muat_tabel(self, _=None):
        def aksi():
            baris = User.tampil_semua_user(self.ui.txtCari.text())
            # kolom password hanya ditampilkan sebagai bintang
            self.isi_tabel(self.ui.tblUser, baris, {2: lambda v: "********"})
        self.jalankan(aksi)

    def pilih_baris(self):
        r = self.baris_terpilih(self.ui.tblUser)
        if r < 0:
            return
        user = User.ambil_user(self.ui.tblUser.item(r, 0).text())
        if user is None:
            return
        self.ui.txtUsername.setText(user.get_username())
        self.ui.txtUsername.setReadOnly(True)       # username adalah kunci data
        self.ui.txtNama.setText(user.get_nama())
        self.ui.txtPassword.clear()
        self.ui.txtPassword.setPlaceholderText("Kosongkan jika tidak diubah")
        self.ui.cmbLevel.setCurrentText(user.get_level())

    def bersihkan(self):
        self.ui.txtUsername.clear()
        self.ui.txtUsername.setReadOnly(False)
        self.ui.txtNama.clear()
        self.ui.txtPassword.clear()
        self.ui.txtPassword.setPlaceholderText("")
        self.ui.cmbLevel.setCurrentIndex(0)
        self.ui.tblUser.clearSelection()

    def tambah(self):
        def aksi():
            user = User()
            user.set_username(self.ui.txtUsername.text())
            user.set_nama(self.ui.txtNama.text())
            user.set_password(self.ui.txtPassword.text())     # wajib diisi saat tambah
            user.set_level(self.ui.cmbLevel.currentText())
            user.tambah_user()
            self.info("User berhasil ditambahkan.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def ubah(self):
        if not self.ui.txtUsername.isReadOnly():
            self.peringatan("Pilih user pada tabel terlebih dahulu.")
            return

        def aksi():
            user = User()
            user.set_username(self.ui.txtUsername.text())
            user.set_nama(self.ui.txtNama.text())
            user.set_level(self.ui.cmbLevel.currentText())
            if self.ui.txtPassword.text():
                user.set_password(self.ui.txtPassword.text())
            user.ubah_user()
            self.info("User berhasil diubah.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)

    def hapus(self):
        if not self.ui.txtUsername.isReadOnly():
            self.peringatan("Pilih user pada tabel terlebih dahulu.")
            return
        username = self.ui.txtUsername.text()
        if username == Sesi.get_user_aktif().get_username():
            self.peringatan("Akun yang sedang dipakai login tidak boleh dihapus.")
            return
        if not self.konfirmasi("Hapus User", f"Yakin ingin menghapus user '{username}'?"):
            return

        def aksi():
            user = User()
            user.set_username(username)
            user.hapus_user()
            self.info("User berhasil dihapus.")
            self.bersihkan()
            self.muat_tabel()
        self.jalankan(aksi)