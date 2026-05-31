from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
import MySQLdb as mdb
from amd import Ui_MainWindow
import sys
import os

conn = mdb.connect(host='127.127.126.50', user='root', password='', database='onl')
cursor = conn.cursor()

image_folder = 'images'

class AdminWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)


        self.cards_layout = QVBoxLayout()
        self.ui.scrollAreaWidgetContents.setLayout(self.cards_layout)

        self.ui.categoryComboBox.addItem("Все категории", None)
        cursor.execute("SELECT id, name FROM categories")
        for cid, name in cursor.fetchall():
            self.ui.categoryComboBox.addItem(name, cid)

        self.ui.manufactureComboBox.addItem("Все бренды", None)
        cursor.execute("SELECT id, name FROM brands")
        for bid, name in cursor.fetchall():
            self.ui.manufactureComboBox.addItem(name, bid)

        self.ui.sortComboBox.addItems(["названию", "увеличению цены", "уменьшению цены"])

        self.ui.searchEdit.textChanged.connect(self.load_items)
        self.ui.categoryComboBox.currentIndexChanged.connect(self.load_items)
        self.ui.manufactureComboBox.currentIndexChanged.connect(self.load_items)
        self.ui.sortComboBox.currentIndexChanged.connect(self.load_items)
        self.load_items()

    def load_items(self):
        for i in reversed(range(self.cards_layout.count())):
            self.cards_layout.itemAt(i).widget().deleteLater()

        search = self.ui.searchEdit.text().strip().lower()
        cat_id = self.ui.categoryComboBox.currentData()
        brand_id = self.ui.manufactureComboBox.currentData()
        sort = self.ui.sortComboBox.currentText()

        query = """
        SELECT i.name, i.price, i.quantity, i.discount, i.image, c.name, b.name
        FROM items i
        LEFT JOIN categories c ON i.category_id = c.id
        LEFT JOIN brands b on i.brand_id = b.id
        WHERE 1=1
        """
        params = []

        if search:
            query += " AND LOWER(i.name) LIKE %s"
            params.append(f"%{search}%")
        if cat_id:
            query += " AND i.category_id = %s"
            params.append(cat_id)
        if brand_id:
            query += " AND i.brand_id = %s"
            params.append(brand_id)

        if sort == "уменьшению цены":
            query += " ORDER BY i.price DESC"
        elif sort == "увеличению цены":
            query += " ORDER BY i.price ASC"
        else:
            query += " ORDER BY i.name"

        cursor.execute(query, params)

        for row in cursor.fetchall():
            name, price, qty, discount, image, category, brand = row

            card = QFrame()
            card.setFrameShape(QFrame.Shape.Box)
            layout = QHBoxLayout(card)

            photo = QLabel()
            photo.setFixedSize(100, 100)

            if image:
                full_path = os.path.join(os.path.dirname(__file__), image_folder, image)
                if os.path.exists(full_path):
                    pix = QPixmap(full_path)
                    if not pix.isNull():
                        pix = pix.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio)
                        photo.setPixmap(pix)
                    else:
                        photo.setText("Ошибка")
                else:
                    photo.setText("Нет фото")
            else:
                photo.setText("Нет фото")
            text = f"{name}\n"
            if category:
                text += f"Категория: {category}\n"
            if brand:
                text += f"Бренд: {brand}\n"
            text += f"Цена: {price} руб.\nВ наличии: {qty}"
            if discount and int(discount) > 0:
                final_price = price * (100 - int(discount)) / 100
                text += f"Скидка: {discount}\n Итого: {final_price} руб."
            layout.addWidget(photo)
            layout.addWidget(QLabel(text))
            self.cards_layout.addWidget(card)
if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = AdminWindow()
    win.show()
    sys.exit(app.exec())


