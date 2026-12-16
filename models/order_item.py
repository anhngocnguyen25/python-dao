"""Thực thể tương ứng với bảng ``order_items``."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Mapping, Optional


@dataclass
class OrderItem:
    """Một dòng chi tiết trong đơn hàng.

    ``price`` là giá tại thời điểm đặt hàng, được lưu riêng để
    không bị ảnh hưởng khi giá sản phẩm thay đổi về sau.
    """

    quantity: int
    price: Decimal
    order_id: int
    product_id: int
    id: Optional[int] = None

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "OrderItem":
        """Tạo đối tượng OrderItem từ một dòng dữ liệu (dict) của MySQL."""
        return cls(
            id=row["id"],
            quantity=row["quantity"],
            price=row["price"],
            order_id=row["order_id"],
            product_id=row["product_id"],
        )
