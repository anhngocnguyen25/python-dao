"""Unit test cho các lớp DAO bằng kết nối giả lập (không cần MySQL thật).

Chạy bằng: python -m unittest discover -s tests -v
"""

from __future__ import annotations

import unittest
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal
from typing import Any, Iterator, Optional

from dao.category_dao import CategoryDAO
from dao.order_dao import OrderDAO
from dao.order_item_dao import OrderItemDAO
from dao.product_dao import ProductDAO
from dao.user_dao import UserDAO
from models.category import Category
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User


class FakeCursor:
    """Cursor giả lập: ghi lại câu SQL và tham số đã thực thi."""

    def __init__(self, db: "FakeDatabase") -> None:
        self._db = db
        self.lastrowid = db.lastrowid
        self.rowcount = db.rowcount

    def __enter__(self) -> "FakeCursor":
        return self

    def __exit__(self, *exc_info: Any) -> None:
        return None

    def execute(self, query: str, params: tuple[Any, ...] = ()) -> None:
        self._db.executed.append((query, params))

    def fetchall(self) -> list[dict[str, Any]]:
        return self._db.fetchall_result

    def fetchone(self) -> Optional[dict[str, Any]]:
        return self._db.fetchone_result


class FakeConnection:
    """Kết nối giả lập với cursor/commit/rollback như MySQL thật."""

    def __init__(self, db: "FakeDatabase") -> None:
        self._db = db

    def cursor(self, dictionary: bool = False) -> FakeCursor:
        assert dictionary, "DAO phải dùng cursor(dictionary=True)"
        return FakeCursor(self._db)

    def commit(self) -> None:
        self._db.commits += 1

    def rollback(self) -> None:
        self._db.rollbacks += 1


class FakeDatabase:
    """Trạng thái dùng chung cho các kết nối giả lập trong một test."""

    def __init__(self) -> None:
        self.executed: list[tuple[str, tuple[Any, ...]]] = []
        self.fetchall_result: list[dict[str, Any]] = []
        self.fetchone_result: Optional[dict[str, Any]] = None
        self.lastrowid = 99
        self.rowcount = 1
        self.commits = 0
        self.rollbacks = 0

    @contextmanager
    def connection_factory(self) -> Iterator[FakeConnection]:
        yield FakeConnection(self)

    @property
    def last_query(self) -> str:
        return self.executed[-1][0]

    @property
    def last_params(self) -> tuple[Any, ...]:
        return self.executed[-1][1]


class UserDAOTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = FakeDatabase()
        self.dao = UserDAO(connection_factory=self.db.connection_factory)

    def test_insert_uses_prepared_statement_and_sets_id(self) -> None:
        user = User(email="a@example.com", password="hash", role="CUSTOMER")
        new_id = self.dao.insert(user)

        self.assertEqual(new_id, 99)
        self.assertEqual(user.id, 99)
        self.assertIn("INSERT INTO users", self.db.last_query)
        self.assertIn("%s", self.db.last_query)
        self.assertNotIn("a@example.com", self.db.last_query)
        self.assertEqual(
            self.db.last_params, ("a@example.com", "hash", "CUSTOMER")
        )
        self.assertEqual(self.db.commits, 1)

    def test_get_by_id_maps_row_to_user(self) -> None:
        self.db.fetchone_result = {
            "id": 1,
            "email": "a@example.com",
            "password": "hash",
            "role": "ADMIN",
        }
        user = self.dao.get_by_id(1)

        self.assertEqual(
            user, User(id=1, email="a@example.com", password="hash", role="ADMIN")
        )
        self.assertEqual(self.db.last_params, (1,))

    def test_get_by_id_returns_none_when_missing(self) -> None:
        self.db.fetchone_result = None
        self.assertIsNone(self.dao.get_by_id(12345))

    def test_update_requires_id(self) -> None:
        with self.assertRaises(ValueError):
            self.dao.update(
                User(email="a@example.com", password="hash", role="CUSTOMER")
            )

    def test_update_and_delete_return_true(self) -> None:
        user = User(id=1, email="a@example.com", password="hash", role="ADMIN")
        self.assertTrue(self.dao.update(user))
        self.assertTrue(self.dao.delete(1))
        self.assertIn("DELETE FROM users WHERE id = %s", self.db.last_query)


class OtherDAOTest(unittest.TestCase):
    """Kiểm tra nhanh CRUD của 4 DAO còn lại."""

    def setUp(self) -> None:
        self.db = FakeDatabase()
        factory = self.db.connection_factory
        self.category_dao = CategoryDAO(connection_factory=factory)
        self.product_dao = ProductDAO(connection_factory=factory)
        self.order_dao = OrderDAO(connection_factory=factory)
        self.order_item_dao = OrderItemDAO(connection_factory=factory)

    def test_category_crud(self) -> None:
        category = Category(name="Điện thoại", thumbnail="phone.png")
        self.assertEqual(self.category_dao.insert(category), 99)

        self.db.fetchall_result = [
            {"id": 99, "name": "Điện thoại", "thumbnail": "phone.png"}
        ]
        self.assertEqual(self.category_dao.get_all(), [category])

        category.name = "Máy tính bảng"
        self.assertTrue(self.category_dao.update(category))
        self.assertTrue(self.category_dao.delete(category.id))

    def test_product_insert_without_created_at_uses_current_timestamp(self) -> None:
        product = Product(
            name="iPhone 15", price=Decimal("20000000"), quantity=10,
            category_id=1,
        )
        self.product_dao.insert(product)
        self.assertIn("CURRENT_TIMESTAMP", self.db.last_query)
        self.assertNotIn("iPhone 15", self.db.last_query)

    def test_product_get_by_category_id(self) -> None:
        created_at = datetime(2026, 12, 16, 10, 0, 0)
        self.db.fetchall_result = [
            {
                "id": 5,
                "name": "iPhone 15",
                "description": None,
                "price": Decimal("20000000"),
                "quantity": 10,
                "view": 3,
                "category_id": 1,
                "created_at": created_at,
            }
        ]
        products = self.product_dao.get_by_category_id(1)
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0].created_at, created_at)
        self.assertEqual(self.db.last_params, (1,))

    def test_order_and_order_item_crud(self) -> None:
        order = Order(code="ORD-1", status="PENDING", user_id=1)
        self.assertEqual(self.order_dao.insert(order), 99)
        order.status = "CONFIRMED"
        self.assertTrue(self.order_dao.update(order))

        item = OrderItem(
            quantity=2, price=Decimal("20000000"), order_id=99, product_id=5
        )
        self.assertEqual(self.order_item_dao.insert(item), 99)
        item.quantity = 3
        self.assertTrue(self.order_item_dao.update(item))
        self.assertTrue(self.order_item_dao.delete(item.id))
        self.assertTrue(self.order_dao.delete(order.id))


if __name__ == "__main__":
    unittest.main()
