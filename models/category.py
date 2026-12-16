"""Thực thể tương ứng với bảng ``categories``."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional


@dataclass
class Category:
    """Một danh mục sản phẩm."""

    name: str
    thumbnail: Optional[str] = None
    id: Optional[int] = None

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Category":
        """Tạo đối tượng Category từ một dòng dữ liệu (dict) của MySQL."""
        return cls(
            id=row["id"],
            name=row["name"],
            thumbnail=row["thumbnail"],
        )
