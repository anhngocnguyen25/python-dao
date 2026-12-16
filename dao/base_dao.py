"""Lớp DAO cơ sở: gom phần mở kết nối và thực thi SQL dùng chung.

Mỗi lớp DAO con vẫn tự viết câu lệnh SQL của bảng mình phụ trách;
lớp cơ sở chỉ giúp tránh lặp lại đoạn mở/đóng kết nối, commit và
lấy kết quả. Mọi giá trị từ người dùng đều được truyền qua tham số
``%s`` (prepared statement), không bao giờ nối chuỗi vào câu SQL.
"""

from __future__ import annotations

from typing import Any, Callable, ContextManager, Optional

from config.database import get_connection


class BaseDAO:
    """Cung cấp các hàm hỗ trợ truy vấn cho các lớp DAO con."""

    def __init__(
        self,
        connection_factory: Callable[[], ContextManager[Any]] = get_connection,
    ) -> None:
        # Cho phép truyền một factory khác khi kiểm thử (unit test).
        self._connection_factory = connection_factory

    def _fetch_all(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> list[dict[str, Any]]:
        """Thực thi câu SELECT và trả về tất cả các dòng dạng dict."""
        with self._connection_factory() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()

    def _fetch_one(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> Optional[dict[str, Any]]:
        """Thực thi câu SELECT và trả về một dòng, hoặc None."""
        with self._connection_factory() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query, params)
                return cursor.fetchone()

    def _execute(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> tuple[int, int]:
        """Thực thi INSERT/UPDATE/DELETE rồi commit.

        Trả về cặp ``(lastrowid, rowcount)``: id vừa được tạo
        (với INSERT) và số dòng bị ảnh hưởng.
        """
        with self._connection_factory() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(query, params)
                lastrowid = cursor.lastrowid
                rowcount = cursor.rowcount
            connection.commit()
            return lastrowid, rowcount
