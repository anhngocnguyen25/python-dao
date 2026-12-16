"""Thực thể tương ứng với bảng ``products``."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any, Mapping, Optional


@dataclass
class Product:
    """Một sản phẩm thuộc về một danh mục (``category_id``)."""

    name: str
    price: Decimal
    category_id: int
    description: Optional[str] = None
    quantity: int = 0
    view: int = 0
    created_at: Optional[datetime] = None
    id: Optional[int] = None

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Product":
        """Tạo đối tượng Product từ một dòng dữ liệu (dict) của MySQL."""
        return cls(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            price=row["price"],
            quantity=row["quantity"],
            view=row["view"],
            category_id=row["category_id"],
            created_at=row["created_at"],
        )
