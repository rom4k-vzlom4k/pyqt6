from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget

from db import get_products, supplier_load, sort_manager


class Manager(QWidget):
    def __init__(self, fio):
        super().__init__()

        self.fio = fio
        uic.loadUi("C:/Users/user/Desktop/podgotovka3/manager.ui", self)

        self.fio_label.setText(fio)

        self.logout_button.clicked.connect(self.logout)
        self.suppliers()
        self.load_products()
        self.search_edit.textChanged.connect(self.load_products)
        self.supplier.currentTextChanged.connect(self.load_products)
        self.sort.currentTextChanged.connect(self.load_products)

    def logout(self):
        from login_window import LoginWindow
        self.login = LoginWindow()
        self.login.show()
        self.close()

    def load_products(self):
        search = self.search_edit.text()
        supplier = self.supplier.currentText()
        sort_text = self.sort.currentText()

        products = sort_manager(search, supplier, sort_text)
        row = 0
        column = 0
        while self.gridLayout.count():
            item = self.gridLayout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.setParent(None)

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
            widget.photo.setPixmap(pixmap)
            self.gridLayout.addWidget(widget, row, column)
            row = row + 1

    def suppliers(self):
        self.supplier.clear()

        self.supplier.addItem("Все поставщики")
        supp = supplier_load()
        for s in supp:
            self.supplier.addItem(s["supplier_name"])

