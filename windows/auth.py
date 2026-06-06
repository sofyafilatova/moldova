from PyQt6.QtWidgets import QWidget, QMessageBox

from database.database import Database
from ui_to_py.login import Ui_Login
from windows.main_win import GuestWin, MainWin


class Auth(QWidget, Ui_Login):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db=Database()

        self.guest_win=None
        self.main_win=None

        self.btn_guest.clicked.connect(self.open_guest)
        self.btn_login.clicked.connect(self.open_main)


    def open_guest(self):
        self.guest_win=GuestWin()
        self.guest_win.show()
        self.close()


    def open_main(self):
        login=self.input_login.text()
        passw=self.input_password.text()

        result=self.db.check_auth(login, passw)
        if result:
            QMessageBox.information(self, "Успех", "Добро пожаловать!")
            self.main_win=MainWin(result)
            self.main_win.show()
            self.close()
        else:
            QMessageBox.warning(self, "Ошибка", "Попробуйте снова")
            return