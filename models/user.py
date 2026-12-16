"""Thực thể tương ứng với bảng ``users``."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional


@dataclass
class User:
    """Một người dùng của cửa hàng.

    Lưu ý: ``password`` nên chứa mật khẩu đã được băm (hash),
    không bao giờ lưu mật khẩu gốc trong ứng dụng thực tế.
    """

    email: str
    password: str
    role: str
    id: Optional[int] = None

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "User":
        """Tạo đối tượng User từ một dòng dữ liệu (dict) của MySQL."""
        return cls(
            id=row["id"],
            email=row["email"],
            password=row["password"],
            role=row["role"],
        )
