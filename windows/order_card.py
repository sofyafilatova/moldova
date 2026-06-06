from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame

from ui_to_py.orders_frame import Ui_Frame


class OrderCard(QFrame, Ui_Frame):
    clicked=pyqtSignal(dict)
    def __init__(self, ord_info):
        super().__init__()
        self.setupUi(self)

        self.ord_info=ord_info

        self.number.setText(str(ord_info['article']))
        self.client.setText(str(ord_info['full_name']))
        self.address.setText(str(ord_info['address']))
        self.order_date.setText(str(ord_info['order_date']))
        self.delivery_date.setText(str(ord_info['delivery_date']))

        self.status_order.setText(str(ord_info['stat_name']))

    def mousePressEvent(self, event):
        self.clicked.emit(self.ord_info)
        return super().mousePressEvent(event)



