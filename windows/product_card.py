import os

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFrame

from ui_to_py.frame_prod import Ui_Frame


class ProductCard(QFrame, Ui_Frame):
    clicked=pyqtSignal(dict)
    double_clicked=pyqtSignal(dict)
    def __init__(self, prod_info):
        super().__init__()
        self.setupUi(self)


        self.prod_info=prod_info

        #  id_pr | pr_name | description  | price | quantity | discount | img | cat_name  | man_name   | sup_name   |
        if self.prod_info['img'] and os.path.exists(os.path.join("images", self.prod_info['img'])):
            photo_path=os.path.join("images", self.prod_info['img'])
            pixmap=QPixmap(photo_path)
            pixmap=pixmap.scaled(200, 200)
            self.photo.setPixmap(pixmap)
        else:
            self.photo.setText("Фото товара пока нет")

        self.name.setText(self.prod_info['pr_name'])
        self.category.setText(self.prod_info['cat_name'])
        self.descr.setText(self.prod_info['description'])
        self.supplier.setText(self.prod_info['sup_name'])
        self.manufacture.setText(self.prod_info['man_name'])
        self.label_regular.setText(str(self.prod_info['price']))
        self.quantity.setText(str(self.prod_info['quantity']))

        if self.prod_info['discount'] and self.prod_info['discount']>0:
            self.label_regular.setStyleSheet("color: red; text-decoration: line-through;")
            price=float(self.prod_info['price'])
            discount=float(self.prod_info['discount'])
            with_discount=price-(price*(discount/100))

            self.discount.setText(f"Скидка: {int(discount)}%")
            self.with_discount.setText(f"{with_discount:.2f}")


    def mousePressEvent(self, event):
        self.clicked.emit(self.prod_info)
        return super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, a0):
        self.double_clicked.emit(self.prod_info)
        return super().mouseDoubleClickEvent(a0)
            
            





