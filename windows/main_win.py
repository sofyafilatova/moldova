import os.path
import shutil
from pathlib import Path

import pymysql
from PyQt6.QtWidgets import QMainWindow, QMenu, QMessageBox

from database.database import Database
from ui_to_py.main_win import Ui_MainWindow
from windows.dialog_product import DialogProduct
from windows.order_card import OrderCard
from windows.order_dialog import OrderDialog
from windows.product_card import ProductCard

class MainWin(QMainWindow, Ui_MainWindow):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.db=Database()

        self.user=user

        user_menu=self.menuBar().findChild(QMenu, "menu")
        if user_menu:
            user_menu.setTitle(self.user['full_name'])


        if self.user['role_id']==1:
            self.setWindowTitle("Интерфейс клиента")
            self.tabWidget.setTabVisible(1, False)
            self.lineEdit_search.hide()
            self.comboBox_sortage.hide()
            self.comboBox_categories.hide()
            self.btn_add_prod.hide()
            self.btn_delete_prod.hide()
        if self.user['role_id'] == 2:
            self.setWindowTitle("Интерфейс менеджера")
            self.btn_add_prod.hide()
            self.btn_delete_prod.hide()
            self.btn_add_order.hide()
            self.btn_delete_order.hide()
            self.btn_edit_order.hide()
        else:
            self.setWindowTitle("Интерфейс администратора")

        self.action.triggered.connect(self.go_back)

        self.show_products()
        self.show_orders()

        self.lineEdit_search.textChanged.connect(self.by_name)
        self.comboBox_categories.addItem("Все категории")
        categories=self.db.get_categories()
        for cat in categories:
            self.comboBox_categories.addItem(cat['name'])

        self.comboBox_categories.currentTextChanged.connect(self.by_categories)

        self.comboBox_sortage.addItem("Все")
        self.comboBox_sortage.addItem("По убыванию цены")
        self.comboBox_sortage.addItem("По возрастанию цены")
        self.comboBox_sortage.currentTextChanged.connect(self.by_type)

        self.selected=None
        self.btn_add_prod.clicked.connect(self.add_product)
        self.btn_delete_prod.clicked.connect(self.delete_product)

        self.selected_order=None
        self.btn_add_order.clicked.connect(self.add_order)
        self.btn_edit_order.clicked.connect(self.edit_order)
        self.btn_delete_order.clicked.connect(self.delete_order)

    def show_products(self):
        self.clear_layout(self.verticalLayout_products)
        products=self.db.get_products()
        for pr in products:
            card=ProductCard(pr)
            card.clicked.connect(self.product_on_clicked)
            card.double_clicked.connect(self.update_product)
            self.verticalLayout_products.addWidget(card)


    def product_on_clicked(self, product):
        self.selected=product

    def order_on_clicked(self, order):
        self.selected_order=order

    def add_product(self):
        dialog=DialogProduct()
        if dialog.exec():
            name, descr, categ, supp, man, price, quant, disc, image=dialog.get_data()
            if not name or not descr or not price:
                QMessageBox.warning(self, "Ошибка", "Заполните обяз поля")
                return
            if image:
                photo_name=Path(image).name
                photo_new_path=Path(f"images/{photo_name}")
                if os.path.abspath(image)!=os.path.abspath(photo_new_path):
                    shutil.copy2(image, photo_new_path)
            else:
                photo_name=None
            result=self.db.add_product(name, descr, categ, supp, man, price, quant, disc, photo_name)
            if result:
                QMessageBox.information(self, "Успех", "Товар добавлен")
                self.show_products()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось добавить товар")
                return

        self.selected=None

    def update_product(self, pr):
        dialog = DialogProduct(item=pr)
        if dialog.exec():
            name, descr, categ, supp, man, price, quant, disc, image = dialog.get_data()
            if not name or not descr or not price:
                QMessageBox.warning(self, "Ошибка", "Заполните обяз поля")
                return
            if image and os.path.exists(image):
                photo_name = Path(image).name
                photo_new_path = Path(f"images/{photo_name}")
                if os.path.abspath(image) != os.path.abspath(photo_new_path):
                    shutil.copy2(image, photo_new_path)
            else:
                photo_name = image if image else None

            result = self.db.update_product(pr['id_pr'], name, descr, categ, supp, man, price, quant, disc, photo_name)
            if result:
                QMessageBox.information(self, "Успех", "Данные о товаре обновлены")
                self.show_products()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось обновить данные товара")
                return

        self.selected = None


    def delete_product(self):
        if self.selected is None:
            QMessageBox.warning(self, "Ошибка", "Товар для удаления не выбран")
            return
        reply=QMessageBox.question(
            self,
            "Удаление",
            f"Вы уверены в удалении товара {self.selected['pr_name']}?",
            QMessageBox.StandardButton.No | QMessageBox.StandardButton.Yes
        )
        if reply==QMessageBox.StandardButton.Yes:
            try:
                result=self.db.delete_product(self.selected['id_pr'])
                if result:
                    QMessageBox.information(self, "Успех", "Товар удален")
                    self.show_products()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось удалить товар")
                    return
            except pymysql.IntegrityError:
                QMessageBox.warning(self, "Ошибка", "Нельзя удалить товар: он используется в заказах")
                return
        self.selected=None


    def by_name(self):
        self.refresh_products()


    def by_categories(self):
        self.refresh_products()


    def by_type(self):
        self.refresh_products()



    def refresh_products(self):
        search=self.lineEdit_search.text().lower()
        category=self.comboBox_categories.currentText()
        sortage=self.comboBox_sortage.currentText()

        self.clear_layout(self.verticalLayout_products)
        products=self.db.get_products()
        filtered_products=[]

        for pr in products:
            search_ok=(search=="" or pr['pr_name'].lower().startswith(search))
            category_ok=(category=="Все категории" or category==pr['cat_name'])
            if search_ok and category_ok:
                filtered_products.append(pr)

        def get_price(pr):
            if pr['discount'] and pr['discount']>0:
                price = float(pr['price'])
                discount = float(pr['discount'])
                actual_price = price - (price * (discount / 100))
                return float(actual_price)
            return float(pr['price'])

        if sortage=="По убыванию цены":
            filtered_products.sort(key=lambda x: float(get_price(x)), reverse=True)
        if sortage == "По возрастанию цены":
            filtered_products.sort(key=lambda x: float(get_price(x)), reverse=False)

        for pr in filtered_products:
            card = ProductCard(pr)
            card.clicked.connect(self.product_on_clicked)
            card.double_clicked.connect(self.update_product)
            self.verticalLayout_products.addWidget(card)


    def show_orders(self):
        self.clear_layout(self.verticalLayout_orders)
        orders=self.db.get_orders()
        for ord in orders:
            card=OrderCard(ord)
            card.clicked.connect(self.order_on_clicked)
            self.verticalLayout_orders.addWidget(card)


    def add_order(self):
        dialog=OrderDialog(self.user)
        if dialog.exec():
            self.show_orders()

    def edit_order(self):
        if not self.selected_order:
            QMessageBox.warning(self, "Ошибка", "Не выбран заказ для удаления")
            return
        dialog = OrderDialog(self.user, order=self.selected_order)
        if dialog.exec():
            self.show_orders()


    def delete_order(self):
        if self.selected_order is None:
            QMessageBox.warning(self, "Ошибка", "Заказ для удаления не выбран")
            return
        reply=QMessageBox.question(
            self,
            "Удаление",
            f"Вы уверены в удалении заказа с артикулом {self.selected_order['article']}?",
            QMessageBox.StandardButton.No | QMessageBox.StandardButton.Yes
        )
        if reply==QMessageBox.StandardButton.Yes:
            result=self.db.delete_order(self.selected_order['id_ord'])
            if result:
                QMessageBox.information(self, "Успех", "Заказ удален")
                self.show_orders()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить заказ")
                return
        self.selected_order=None

    def clear_layout(self, layout):
        while layout.count():
            item=layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()


    def go_back(self):
        from windows.auth import Auth
        self.winow_back=Auth()
        self.winow_back.show()
        self.close()



class GuestWin(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db=Database()


        self.setWindowTitle("Интерфейс гостя")

        self.tabWidget.setTabVisible(1, False)
        self.lineEdit_search.hide()
        self.comboBox_sortage.hide()
        self.comboBox_categories.hide()
        self.btn_add_prod.hide()
        self.btn_delete_prod.hide()

        self.action.triggered.connect(self.go_back)
        self.winow_back=None

        products=self.db.get_products()
        for pr in products:
            card=ProductCard(pr)
            self.verticalLayout_products.addWidget(card)



    def go_back(self):
        from windows.auth import Auth
        self.winow_back=Auth()
        self.winow_back.show()
        self.close()