import pymysql
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6 import uic
import db
from db import get_products


class ClientWindow(QWidget):
    def __init__(self, fio = None):
        super().__init__()
        self.fio = fio
        uic.loadUi("C:/Users/user/Desktop/podgotovka3/client.ui", self)

        self.fio_label.setText(fio)

        self.logout_button.clicked.connect(self.logout)
        self.load_products()

    def logout(self):
        from login_window import LoginWindow
        self.login = LoginWindow()
        self.login.show()
        self.close()


    def load_products(self):
        products = get_products()
        row = 0
        column = 0

        for product in products:
            widget = uic.loadUi("C:/Users/user/Desktop/podgotovka3/card.ui")
            widget.name.setText(f"{product['category_name']} | {product['product_name']}")
            widget.description.setText(f"Описание: {product['description']}")
            widget.manufacturer.setText(f"Производитель: {product['manufacturer_name']}")
            widget.supplier.setText(f"Поставщик: {product['supplier_name']}")
            widget.price.setText(f"Цена: {product['price']} рублей")
            widget.unit.setText(f"Единица измерения: {product['unit']}")
            widget.quantity.setText(f"Количество на складе: {product['stock_quantity']}")
            widget.discount.setText(f"Действующая скидка: {product['discount_percent']}%")
            self.image_path = product['photo_file']
            if self.image_path:
                pixmap = QPixmap(self.image_path)
                widget.photo.setPixmap(pixmap)
            else:
                pixmap = QPixmap(
                    "C:/Users/user/Desktop/import/Icon.JPG")
                widget.photo.setPixmap(pixmap)
            discount = product['discount_percent']
            price = int(product['price'])
            quantity = int(product['stock_quantity'])
            if discount > 15:
                widget.setStyleSheet("background-color: #2e8b57")

            if discount > 0:
                new_price = int(price * (1 - discount / 100))
                widget.price.setText(
                    f"Цена: <span style='color:#ff0000;'> <s>{price}</s> </span>"
                    f"<span style='color:#ffffff;'> {new_price} </span> рублей"
                )
            if quantity <= 0:
                widget.setStyleSheet("background-color: lightblue")
            self.gridLayout.addWidget(widget, row, column)
            row = row + 1
