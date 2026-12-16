"""Thực thể tương ứng với bảng ``orders``."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Optional


@dataclass
class Order:
    """Một đơn hàng do một người dùng (``user_id``) đặt."""

    code: str
    status: str
    user_id: int
    created_at: Optional[datetime] = None
    id: Optional[int] = None

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Order":
        """Tạo đối tượng Order từ một dòng dữ liệu (dict) của MySQL."""
        return cls(
            id=row["id"],
            code=row["code"],
            status=row["status"],
            user_id=row["user_id"],
            created_at=row["created_at"],
        )
