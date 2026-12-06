import os
import sys

# harus diatur sebelum QApplication dibuat
os.environ["QT_FONT_DPI"] = "96"

from PyQt5.QtWidgets import QApplication

from controller.navigator import Navigator


def main():
    app = QApplication(sys.argv)
    navigator = Navigator()
    navigator.tampil("login")
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()