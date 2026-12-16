"""DAO cho bảng ``users``."""

from __future__ import annotations

from typing import Optional

from dao.base_dao import BaseDAO
from models.user import User


class UserDAO(BaseDAO):
    """Các thao tác CRUD trên bảng users."""

    def get_all(self) -> list[User]:
        """Lấy tất cả người dùng."""
        query = "SELECT id, email, password, role FROM users ORDER BY id"
        return [User.from_row(row) for row in self._fetch_all(query)]

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Lấy một người dùng theo id, trả về None nếu không tồn tại."""
        query = "SELECT id, email, password, role FROM users WHERE id = %s"
        row = self._fetch_one(query, (user_id,))
        return User.from_row(row) if row else None

    def get_by_email(self, email: str) -> Optional[User]:
        """Lấy một người dùng theo email, trả về None nếu không tồn tại."""
        query = "SELECT id, email, password, role FROM users WHERE email = %s"
        row = self._fetch_one(query, (email,))
        return User.from_row(row) if row else None

    def insert(self, user: User) -> int:
        """Thêm người dùng mới, gán id vừa tạo vào đối tượng và trả về id đó."""
        query = "INSERT INTO users (email, password, role) VALUES (%s, %s, %s)"
        params = (user.email, user.password, user.role)
        user.id, _ = self._execute(query, params)
        return user.id

    def update(self, user: User) -> bool:
        """Cập nhật người dùng theo id. Trả về True nếu có dòng được sửa."""
        if user.id is None:
            raise ValueError("Không thể cập nhật User chưa có id")
        query = "UPDATE users SET email = %s, password = %s, role = %s WHERE id = %s"
        params = (user.email, user.password, user.role, user.id)
        _, rowcount = self._execute(query, params)
        return rowcount > 0

    def delete(self, user_id: int) -> bool:
        """Xóa người dùng theo id. Trả về True nếu có dòng bị xóa."""
        query = "DELETE FROM users WHERE id = %s"
        _, rowcount = self._execute(query, (user_id,))
        return rowcount > 0
