import os
from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QDialog, QMessageBox, QFileDialog
from db import get_categories, get_manufacturers, get_suppliers, get_product_by_id, add_product, update_product


class AddEditProduct(QDialog):
    def __init__(self, parent=None, product_id=None):
        super().__init__(parent)
        self.product_id = product_id
        self.image_path = ""

        uic.loadUi("C:/Users/user/Desktop/podgotovka3/add_edit_product.ui", self)

        self.fill_combos()
        self.photo_button.clicked.connect(self.choose_photo)
        self.save_button.clicked.connect(self.save)
        self.cancel_button.clicked.connect(self.reject)

        if product_id:
            self.load_data()
        else:
            self.label_id.hide()
            self.id_edit.hide()

    def fill_combos(self):
        for cat in get_categories():
            self.category_combo.addItem(cat['category_name'], cat['category_id'])
        for m in get_manufacturers():
            self.manufacturer_combo.addItem(m['manufacturer_name'], m['manufacturer_id'])
        for s in get_suppliers():
            self.supplier_combo.addItem(s['supplier_name'], s['supplier_id'])

    def load_data(self):
        p = get_product_by_id(self.product_id)
        self.id_edit.setText(str(p['product_id']))
        self.name_edit.setText(p['product_name'])
        self.unit_edit.setText(p['unit'] or "")
        self.price_spin.setValue(float(p['price']))
        self.quantity_spin.setValue(int(p['stock_quantity']))
        self.discount_spin.setValue(int(p['discount_percent']))
        self.description_edit.setPlainText(p['description'] or "")

        idx = self.category_combo.findData(p['category_id'])
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        idx = self.manufacturer_combo.findData(p['manufacturer_id'])
        if idx >= 0:
            self.manufacturer_combo.setCurrentIndex(idx)
        idx = self.supplier_combo.findData(p['supplier_id'])
        if idx >= 0:
            self.supplier_combo.setCurrentIndex(idx)

        if p['photo_file']:
            self.image_path = p['photo_file']
            pixmap = QPixmap(self.image_path)
            self.photo_label.setPixmap(pixmap)

    def choose_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите фото", "", "Изображения (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            self.image_path = file_path
            pixmap = QPixmap(file_path)
            self.photo_label.setPixmap(pixmap)

    def save(self):
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название товара")
            return

        data = {
            'product_name': name,
            'unit': self.unit_edit.text(),
            'price': self.price_spin.value(),
            'stock_quantity': self.quantity_spin.value(),
            'discount_percent': self.discount_spin.value(),
            'description': self.description_edit.toPlainText(),
            'category_id': self.category_combo.currentData(),
            'manufacturer_id': self.manufacturer_combo.currentData(),
            'supplier_id': self.supplier_combo.currentData(),
            'photo_file': self.image_path,
        }
        
        if self.product_id:
            update_product(self.product_id, data)
            QMessageBox.information(self, "Успех", "Товар обновлён!")
        else:
            add_product(data)
            QMessageBox.information(self, "Успех", "Товар добавлен!")

        self.accept()

