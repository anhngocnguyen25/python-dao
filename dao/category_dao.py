"""DAO cho bảng ``categories``."""

from __future__ import annotations

from typing import Optional

from dao.base_dao import BaseDAO
from models.category import Category


class CategoryDAO(BaseDAO):
    """Các thao tác CRUD trên bảng categories."""

    def get_all(self) -> list[Category]:
        """Lấy tất cả danh mục."""
        query = "SELECT id, name, thumbnail FROM categories ORDER BY id"
        return [Category.from_row(row) for row in self._fetch_all(query)]

    def get_by_id(self, category_id: int) -> Optional[Category]:
        """Lấy một danh mục theo id, trả về None nếu không tồn tại."""
        query = "SELECT id, name, thumbnail FROM categories WHERE id = %s"
        row = self._fetch_one(query, (category_id,))
        return Category.from_row(row) if row else None

    def insert(self, category: Category) -> int:
        """Thêm danh mục mới, gán id vừa tạo vào đối tượng và trả về id đó."""
        query = "INSERT INTO categories (name, thumbnail) VALUES (%s, %s)"
        params = (category.name, category.thumbnail)
        category.id, _ = self._execute(query, params)
        return category.id

    def update(self, category: Category) -> bool:
        """Cập nhật danh mục theo id. Trả về True nếu có dòng được sửa."""
        if category.id is None:
            raise ValueError("Không thể cập nhật Category chưa có id")
        query = "UPDATE categories SET name = %s, thumbnail = %s WHERE id = %s"
        params = (category.name, category.thumbnail, category.id)
        _, rowcount = self._execute(query, params)
        return rowcount > 0

    def delete(self, category_id: int) -> bool:
        """Xóa danh mục theo id. Trả về True nếu có dòng bị xóa."""
        query = "DELETE FROM categories WHERE id = %s"
        _, rowcount = self._execute(query, (category_id,))
        return rowcount > 0
