from PyQt6.QtCore import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
import sys
import os
import MySQLdb as mdb
from rega import Ui_MainWindow
from admin_win import AdminWindow
from client_win import ClientWindow

conn = mdb.connect(host='127.127.126.50', user='root', password='', database='onl')
cursor = conn.cursor()

class AuthWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.pushButton.clicked.connect(self.login)
        self.ui.pushButton_2.clicked.connect(self.register)

    def login(self):
        login = self.ui.lineEdit.text()
        password = self.ui.lineEdit_2.text()

        cursor.execute("SELECT role FROM users WHERE login=%s AND password=%s", (login, password))
        user = cursor.fetchone()

        if user:
            if user[0] == 'admin':
                self.win = AdminWindow()
            else:
                self.win = ClientWindow()
            self.win.show()
            self.close()
        else:
            QMessageBox.warning(self,"Ошибка", "Проверьте данные")

    def register(self):
        login = self.ui.lineEdit.text()
        password = self.ui.lineEdit_2.text()

        if login and password:
            try:
                cursor.execute("INSER INTO users (login, password, role) VALUES (%s, %s, 'client')", (login, password))
                conn.commit()
                QMessageBox.information(self, "Успех", "Аккаунт создан")
            except:
                QMessageBox.warning(self, "Ошибка", "Такой аккаунт уже существует")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = AuthWindow()
    win.show()
    sys.exit(app.exec())

