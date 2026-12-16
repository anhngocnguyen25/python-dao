"""DAO cho bảng ``products``."""

from __future__ import annotations

from typing import Optional

from dao.base_dao import BaseDAO
from models.product import Product

_COLUMNS = (
    "id, name, description, price, quantity, `view`, category_id, created_at"
)


class ProductDAO(BaseDAO):
    """Các thao tác CRUD trên bảng products."""

    def get_all(self) -> list[Product]:
        """Lấy tất cả sản phẩm."""
        query = f"SELECT {_COLUMNS} FROM products ORDER BY id"
        return [Product.from_row(row) for row in self._fetch_all(query)]

    def get_by_id(self, product_id: int) -> Optional[Product]:
        """Lấy một sản phẩm theo id, trả về None nếu không tồn tại."""
        query = f"SELECT {_COLUMNS} FROM products WHERE id = %s"
        row = self._fetch_one(query, (product_id,))
        return Product.from_row(row) if row else None

    def get_by_category_id(self, category_id: int) -> list[Product]:
        """Lấy tất cả sản phẩm thuộc một danh mục."""
        query = f"SELECT {_COLUMNS} FROM products WHERE category_id = %s ORDER BY id"
        rows = self._fetch_all(query, (category_id,))
        return [Product.from_row(row) for row in rows]

    def insert(self, product: Product) -> int:
        """Thêm sản phẩm mới, gán id vừa tạo vào đối tượng và trả về id đó.

        Nếu ``created_at`` chưa được đặt, cơ sở dữ liệu sẽ tự điền
        thời gian hiện tại bằng CURRENT_TIMESTAMP.
        """
        if product.created_at is None:
            query = (
                "INSERT INTO products "
                "(name, description, price, quantity, `view`, category_id, created_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)"
            )
            params = (
                product.name,
                product.description,
                product.price,
                product.quantity,
                product.view,
                product.category_id,
            )
        else:
            query = (
                "INSERT INTO products "
                "(name, description, price, quantity, `view`, category_id, created_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)"
            )
            params = (
                product.name,
                product.description,
                product.price,
                product.quantity,
                product.view,
                product.category_id,
                product.created_at,
            )
        product.id, _ = self._execute(query, params)
        return product.id

    def update(self, product: Product) -> bool:
        """Cập nhật sản phẩm theo id (không sửa ``created_at``).

        Trả về True nếu có dòng được sửa.
        """
        if product.id is None:
            raise ValueError("Không thể cập nhật Product chưa có id")
        query = (
            "UPDATE products SET name = %s, description = %s, price = %s, "
            "quantity = %s, `view` = %s, category_id = %s WHERE id = %s"
        )
        params = (
            product.name,
            product.description,
            product.price,
            product.quantity,
            product.view,
            product.category_id,
            product.id,
        )
        _, rowcount = self._execute(query, params)
        return rowcount > 0

    def delete(self, product_id: int) -> bool:
        """Xóa sản phẩm theo id. Trả về True nếu có dòng bị xóa."""
        query = "DELETE FROM products WHERE id = %s"
        _, rowcount = self._execute(query, (product_id,))
        return rowcount > 0
