"""DAO cho bảng ``order_items``."""

from __future__ import annotations

from typing import Optional

from dao.base_dao import BaseDAO
from models.order_item import OrderItem

_COLUMNS = "id, quantity, price, order_id, product_id"


class OrderItemDAO(BaseDAO):
    """Các thao tác CRUD trên bảng order_items."""

    def get_all(self) -> list[OrderItem]:
        """Lấy tất cả chi tiết đơn hàng."""
        query = f"SELECT {_COLUMNS} FROM order_items ORDER BY id"
        return [OrderItem.from_row(row) for row in self._fetch_all(query)]

    def get_by_id(self, order_item_id: int) -> Optional[OrderItem]:
        """Lấy một chi tiết đơn hàng theo id, trả về None nếu không tồn tại."""
        query = f"SELECT {_COLUMNS} FROM order_items WHERE id = %s"
        row = self._fetch_one(query, (order_item_id,))
        return OrderItem.from_row(row) if row else None

    def get_by_order_id(self, order_id: int) -> list[OrderItem]:
        """Lấy tất cả chi tiết thuộc một đơn hàng."""
        query = f"SELECT {_COLUMNS} FROM order_items WHERE order_id = %s ORDER BY id"
        rows = self._fetch_all(query, (order_id,))
        return [OrderItem.from_row(row) for row in rows]

    def insert(self, order_item: OrderItem) -> int:
        """Thêm chi tiết đơn hàng mới và trả về id vừa tạo."""
        query = (
            "INSERT INTO order_items (quantity, price, order_id, product_id) "
            "VALUES (%s, %s, %s, %s)"
        )
        params = (
            order_item.quantity,
            order_item.price,
            order_item.order_id,
            order_item.product_id,
        )
        order_item.id, _ = self._execute(query, params)
        return order_item.id

    def update(self, order_item: OrderItem) -> bool:
        """Cập nhật chi tiết đơn hàng theo id.

        Trả về True nếu có dòng được sửa.
        """
        if order_item.id is None:
            raise ValueError("Không thể cập nhật OrderItem chưa có id")
        query = (
            "UPDATE order_items SET quantity = %s, price = %s, "
            "order_id = %s, product_id = %s WHERE id = %s"
        )
        params = (
            order_item.quantity,
            order_item.price,
            order_item.order_id,
            order_item.product_id,
            order_item.id,
        )
        _, rowcount = self._execute(query, params)
        return rowcount > 0

    def delete(self, order_item_id: int) -> bool:
        """Xóa chi tiết đơn hàng theo id. Trả về True nếu có dòng bị xóa."""
        query = "DELETE FROM order_items WHERE id = %s"
        _, rowcount = self._execute(query, (order_item_id,))
        return rowcount > 0
