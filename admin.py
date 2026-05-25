from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QMessageBox
from db import supplier_load, sort_manager, delete_product, product_in_orders


class AdminWindow(QWidget):
    def __init__(self, fio):
        super().__init__()
        self.fio = fio
        self.selected_id = None
        uic.loadUi("C:/Users/user/Desktop/podgotovka3/admin.ui", self)
        self.fio_label.setText(fio)
        self.logout_button.clicked.connect(self.logout)
        self.add.clicked.connect(self.add_product)
        self.edit.clicked.connect(self.edit_product)
        self.delete_button.clicked.connect(self.delete_product)
        self.fill_suppliers()
        self.load_products()
        self.search_edit.textChanged.connect(self.load_products)
        self.supplier.currentTextChanged.connect(self.load_products)
        self.sort.currentTextChanged.connect(self.load_products)

    def logout(self):
        from login_window import LoginWindow
        self.login = LoginWindow()
        self.login.show()
        self.close()

    def fill_suppliers(self):
        self.supplier.clear()
        self.supplier.addItem("Все поставщики")
        for s in supplier_load():
            self.supplier.addItem(s['supplier_name'])

    def load_products(self):
        self.selected_id = None
        search = self.search_edit.text()
        supplier = self.supplier.currentText()
        sort_text = self.sort.currentText()
        products = sort_manager(search, supplier, sort_text)
        while self.gridLayout.count():
            item = self.gridLayout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
        row = 0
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
            self.image_path = product['photo_file']
            if self.image_path:
                pixmap = QPixmap(self.image_path)
            else:
                pixmap = QPixmap("C:/Users/user/Desktop/import/Icon.JPG")
            widget.photo.setPixmap(pixmap)
            pid = product['product_id']
            widget.mousePressEvent = lambda e, p=pid: self.select(p)
            self.gridLayout.addWidget(widget, row, 0)
            row = row + 1

    def select(self, product_id):
        self.selected_id = product_id

    def add_product(self):
        from add_edit_product import AddEditProduct
        dialog = AddEditProduct(self)
        if dialog.exec():
            self.load_products()

    def edit_product(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Внимание", "Выберите товар")
            return
        from add_edit_product import AddEditProduct
        dialog = AddEditProduct(self, product_id=self.selected_id)
        if dialog.exec():
            self.load_products()

    def delete_product(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Внимание", "Выберите товар")
            return
        if product_in_orders(self.selected_id):
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить товар — он есть в заказах")
            return
        reply = QMessageBox.question(self, "Удаление", "Вы уверены?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            delete_product(self.selected_id)
            self.selected_id = None
            self.load_products()
