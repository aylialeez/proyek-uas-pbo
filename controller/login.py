from PyQt5.QtWidgets import QLineEdit, QMainWindow
from mysql.connector import Error

from model.sesi import Sesi
from model.user import Admin
from ui.ui_login import Ui_LoginWindow


class LoginController(QMainWindow):
    def __init__(self, navigator):
        super().__init__()
        self.__navigator = navigator
        self.ui = Ui_LoginWindow()
        self.ui.setupUi(self)

        self.ui.btnLogin.clicked.connect(self.proses_login)
        self.ui.txtPassword.returnPressed.connect(self.proses_login)
        self.ui.txtUsername.returnPressed.connect(self.ui.txtPassword.setFocus)
        self.ui.chkTampilPassword.toggled.connect(self.tampilkan_password)

    def tampilkan_password(self, tampil):
        mode = QLineEdit.Normal if tampil else QLineEdit.Password
        self.ui.txtPassword.setEchoMode(mode)

    def proses_login(self):
        username = self.ui.txtUsername.text().strip()
        password = self.ui.txtPassword.text()
        if not username or not password:
            self.ui.lblPesan.setText("Username dan password wajib diisi.")
            return

        try:
            user = Admin.login(username, password)
        except Error:
            self.ui.lblPesan.setText("Tidak dapat terhubung ke database.")
            return

        if user is None:
            self.ui.lblPesan.setText("Username atau password salah.")
        elif not user.punya_akses_admin():
            self.ui.lblPesan.setText("Aplikasi desktop ini hanya untuk admin.")
        else:
            Sesi.login(user)
            self.__navigator.tampil("menu")