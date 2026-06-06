from PyQt6.QtWidgets import QDialog, QFileDialog, QMessageBox

from database.database import Database
from ui_to_py.dialog_products import Ui_Dialog


class DialogProduct(QDialog, Ui_Dialog):
    def __init__(self, item=None):
        super().__init__()
        self.setupUi(self)
        self.db = Database()

        categories=self.db.get_categories()
        for cat in categories:
            self.comboBox_cat.addItem(cat['name'], cat['id_cat'])

        supplies=self.db.get_suppliers()
        for sup in supplies:
            self.comboBox_sup.addItem(sup['name'], sup['id_supl'])

        maufactur=self.db.get_manu()
        for man in maufactur:
            self.comboBox_man.addItem(man['name'], man['id_man'])

        self.item = item
        if self.item is not None:
            self.set_data()

        self.btn_choose_photo.clicked.connect(self.upload_photo)
        self.btn_save.clicked.connect(self.validate_data)
        self.btn_back.clicked.connect(self.close)


    def upload_photo(self):
        photo_name, _ =QFileDialog.getOpenFileName(self, "Выбор фото", "images", "Images (*.png *.jpg *.jpeg)")
        if photo_name:
            self.lineEdit_photo_path.setText(str(photo_name))

    # | id_pr | pr_name             | description            | price    | quantity | discount | img            | cat_name  | man_name   | sup_name       |
    def set_data(self):
        self.lineEdit_name.setText(self.item['pr_name'])
        self.plainTextEdit_descr.setPlainText(self.item['description'])
        self.comboBox_cat.setCurrentText(self.item['cat_name'])
        self.comboBox_sup.setCurrentText(self.item['sup_name'])
        self.comboBox_man.setCurrentText(self.item['man_name'])
        self.doubleSpinBox_price.setValue(float(self.item['price']))
        self.spinBox_quantity.setValue(int(self.item['quantity']))
        self.spinBox_disc.setValue(int(self.item['discount']))
        self.lineEdit_photo_path.setText(str(self.item['img']))

    def get_data(self):
        return (
            self.lineEdit_name.text(),
            self.plainTextEdit_descr.toPlainText(),
            self.comboBox_cat.currentData(),
            self.comboBox_sup.currentData(),
            self.comboBox_man.currentData(),
            self.doubleSpinBox_price.value(),
            self.spinBox_quantity.value(),
            self.spinBox_disc.value(),
            self.lineEdit_photo_path.text()
        )

    def validate_data(self):
        if not self.lineEdit_name.text():
            QMessageBox.warning(self, "Ошибка", "Заполните имя товара")
            return
        if not self.plainTextEdit_descr.toPlainText():
            QMessageBox.warning(self, "Ошибка", "Заполните описание товара")
            return
        if not self.doubleSpinBox_price.value() or self.doubleSpinBox_price.value()<=0:
            QMessageBox.warning(self, "Ошибка", "Заполните цену. Она должна быть больше нуля")
            return
        if self.spinBox_quantity.value()<0:
            QMessageBox.warning(self, "Ошибка", "Количество не может быть меньше нуля")
            return
        if self.spinBox_disc.value()<0:
            QMessageBox.warning(self, "Ошибка", "Скидка не может быть меньше нуля")
            return
        self.accept()