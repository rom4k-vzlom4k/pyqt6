from PyQt6 import uic
from PyQt6.QtWidgets import QWidget, QMessageBox
from db import get_user
from client import ClientWindow
from manager import Manager
from admin import AdminWindow
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('C:/Users/user/Desktop/podgotovka3/login.ui', self)
        self.login_button.clicked.connect(self.authorize)
        self.guest_window.clicked.connect(self.guest_login)


    def authorize(self):
        login = self.login.text()
        password = self.passwd.text()
        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return
        user = get_user(login, password)
        if not user:
            QMessageBox.warning(self, "Ошибка", "Неверный логин и пароль")
            return
        role_id = user["role_id"]
        fio = f"{user['surname']} {user['name']} {user['patronymic']}"
        role_name = user['role_name']
        if role_id == 1:
            self.window = ClientWindow(fio)
        elif role_id == 2:
            self.window = Manager(fio)
        elif role_id == 3:
            self.window = AdminWindow(fio)

        self.window.show()
        self.close()

        QMessageBox.information(self, "Успех", f"Успех {role_name}")

    def guest_login(self):
        self.window = ClientWindow("Гость")
        self.window.show()
        self.close()
        QMessageBox.information(self, "Успех", f"Успех")
