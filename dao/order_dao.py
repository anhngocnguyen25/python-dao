"""DAO cho bảng ``orders``."""

from __future__ import annotations

from typing import Optional

from dao.base_dao import BaseDAO
from models.order import Order

_COLUMNS = "id, code, status, user_id, created_at"


class OrderDAO(BaseDAO):
    """Các thao tác CRUD trên bảng orders."""

    def get_all(self) -> list[Order]:
        """Lấy tất cả đơn hàng."""
        query = f"SELECT {_COLUMNS} FROM orders ORDER BY id"
        return [Order.from_row(row) for row in self._fetch_all(query)]

    def get_by_id(self, order_id: int) -> Optional[Order]:
        """Lấy một đơn hàng theo id, trả về None nếu không tồn tại."""
        query = f"SELECT {_COLUMNS} FROM orders WHERE id = %s"
        row = self._fetch_one(query, (order_id,))
        return Order.from_row(row) if row else None

    def get_by_user_id(self, user_id: int) -> list[Order]:
        """Lấy tất cả đơn hàng của một người dùng."""
        query = f"SELECT {_COLUMNS} FROM orders WHERE user_id = %s ORDER BY id"
        rows = self._fetch_all(query, (user_id,))
        return [Order.from_row(row) for row in rows]

    def insert(self, order: Order) -> int:
        """Thêm đơn hàng mới, gán id vừa tạo vào đối tượng và trả về id đó.

        Nếu ``created_at`` chưa được đặt, cơ sở dữ liệu sẽ tự điền
        thời gian hiện tại bằng CURRENT_TIMESTAMP.
        """
        if order.created_at is None:
            query = (
                "INSERT INTO orders (code, status, user_id, created_at) "
                "VALUES (%s, %s, %s, CURRENT_TIMESTAMP)"
            )
            params = (order.code, order.status, order.user_id)
        else:
            query = (
                "INSERT INTO orders (code, status, user_id, created_at) "
                "VALUES (%s, %s, %s, %s)"
            )
            params = (order.code, order.status, order.user_id, order.created_at)
        order.id, _ = self._execute(query, params)
        return order.id

    def update(self, order: Order) -> bool:
        """Cập nhật đơn hàng theo id (không sửa ``created_at``).

        Trả về True nếu có dòng được sửa.
        """
        if order.id is None:
            raise ValueError("Không thể cập nhật Order chưa có id")
        query = (
            "UPDATE orders SET code = %s, status = %s, user_id = %s "
            "WHERE id = %s"
        )
        params = (order.code, order.status, order.user_id, order.id)
        _, rowcount = self._execute(query, params)
        return rowcount > 0

    def delete(self, order_id: int) -> bool:
        """Xóa đơn hàng theo id. Trả về True nếu có dòng bị xóa.

        Cần xóa các dòng trong ``order_items`` của đơn hàng trước,
        nếu không khóa ngoại sẽ chặn thao tác xóa.
        """
        query = "DELETE FROM orders WHERE id = %s"
        _, rowcount = self._execute(query, (order_id,))
        return rowcount > 0
