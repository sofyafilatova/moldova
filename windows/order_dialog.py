from PyQt6.QtWidgets import QDialog, QHBoxLayout, QLabel, QSpinBox, QCheckBox, QMessageBox, QWidget
from PyQt6.QtCore import QDateTime
from datetime import datetime

from database.database import Database
from ui_to_py.order_dialog import Ui_OrderDialog


class OrderDialog(QDialog, Ui_OrderDialog):
    def __init__(self, user, order=None):
        super().__init__()
        self.setupUi(self)
        self.db = Database()
        self.order = order
        self.user = user
        self.selected_items = []

        self.btn_cancel.clicked.connect(self.close)

        pickup_points = self.db.get_pickup_points()
        for pick in pickup_points:
            self.combo_address.addItem(pick['address'], pick['id_pick'])

        statuses = self.db.get_statuses()
        for stat in statuses:
            self.comboBox.addItem(stat['name'], stat['id_stat'])

        if order:
            self.label_article.setText(str(self.order['article']))
            self.comboBox.setCurrentText(self.order['stat_name'])
            self.combo_address.setCurrentText(self.order['address'])
            d = self.order['delivery_date']
            if isinstance(d, datetime):
                self.date_delivery.setDateTime(QDateTime(d.year, d.month, d.day, d.hour, d.minute, d.second))
            self.label_products.hide()
            self.scrollArea.hide()
        else:
            self.load_products()
            self.date_delivery.setDateTime(QDateTime.currentDateTime().addDays(5))
            self.label_article.setText(str(self.db.get_next_article()))

        self.btn_save.clicked.connect(self.save_order)

    def load_products(self):
        products = self.db.get_products()
        for pr in products:
            if pr['quantity'] <= 0:
                continue

            widget = QWidget()
            layout = QHBoxLayout(widget)

            cb = QCheckBox()

            if pr['discount'] > 0:
                price = float(pr['price'])
                discount = float(pr['discount'])
                price_product = price - (price * (discount / 100))
                text = QLabel(f"{pr['pr_name']} - {price} руб. Со скидкой {discount}% цена: {price_product:.2f} руб.")
            else:
                price_product = float(pr['price'])
                text = QLabel(f"{pr['pr_name']} - {price_product:.2f} руб.")

            label = QLabel("Количество:")
            spin = QSpinBox()
            spin.setMinimum(1)
            spin.setMaximum(pr['quantity'])
            spin.setEnabled(False)

            cb.toggled.connect(lambda checked, s=spin: s.setEnabled(checked))

            layout.addWidget(cb)
            layout.addWidget(text)
            layout.addWidget(label)
            layout.addWidget(spin)

            widget.cb = cb
            widget.spin = spin
            widget.product_id = pr['id_pr']
            widget.price_product = price_product

            self.verticalLayout_2.addWidget(widget)

    def save_order(self):
        if self.order:
            self.db.update_order(
                self.order['id_ord'],
                self.comboBox.currentData(),
                self.combo_address.currentData(),
                self.date_delivery.dateTime().toString("yyyy-MM-dd HH:mm:ss")
            )
            QMessageBox.information(self, "Успех", "Заказ обновлён")
            self.accept()
            return

        self.selected_items.clear()
        overall_price = 0

        for i in range(self.verticalLayout_2.count()):
            item = self.verticalLayout_2.itemAt(i)
            widget = item.widget()
            if widget and widget.cb.isChecked():
                quantity = widget.spin.value()
                overall_price += widget.price_product * quantity
                self.selected_items.append({
                    'product_id': widget.product_id,
                    'quantity': quantity
                })

        if not self.selected_items:
            QMessageBox.warning(self, "Ошибка", "Выберите товары")
            return

        article = int(self.label_article.text())
        order_data = {
            'client_id': self.user['id_user'],
            'article': article,
            'status_id': self.comboBox.currentData(),
            'address_pick': self.combo_address.currentData(),
            'delivery_data': self.date_delivery.dateTime().toString("yyyy-MM-dd HH:mm:ss"),
            'overall_price': overall_price
        }

        if self.db.create_order(order_data, self.selected_items):
            QMessageBox.information(self, "Успех", f"Заказ №{article} оформлен")
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось оформить заказ")