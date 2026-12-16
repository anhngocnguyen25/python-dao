# python-dao

Bài tập thiết kế mẫu **DAO (Data Access Object)** bằng Python thuần cho cơ sở
dữ liệu **eshop**.

Dự án **không sử dụng ORM** (không SQLAlchemy, Peewee, Tortoise ORM...).
Mọi truy vấn đều là câu lệnh SQL thuần thực thi qua thư viện kết nối
`mysql-connector-python`, và mọi giá trị đều được truyền bằng tham số `%s`
(prepared statement) để chống SQL Injection.

## Lược đồ cơ sở dữ liệu

| Bảng         | Các cột                                                                 | Quan hệ                          |
|--------------|-------------------------------------------------------------------------|----------------------------------|
| `users`      | `id`, `email`, `password`, `role`                                       | 1 user có nhiều `orders`         |
| `categories` | `id`, `name`, `thumbnail`                                               | 1 category có nhiều `products`   |
| `products`   | `id`, `name`, `description`, `price`, `quantity`, `view`, `category_id`, `created_at` | thuộc 1 `categories` |
| `orders`     | `id`, `code`, `status`, `user_id`, `created_at`                         | thuộc 1 `users`                  |
| `order_items`| `id`, `quantity`, `price`, `order_id`, `product_id`                     | thuộc 1 `orders`, 1 `products`   |

## Cấu trúc dự án

```text
python-dao/
├── config/
│   ├── __init__.py
│   └── database.py        # Quản lý kết nối MySQL (mở/đóng an toàn)
├── models/                # Lớp thực thể (Entity/DTO) cho từng bảng
│   ├── __init__.py
│   ├── user.py
│   ├── category.py
│   ├── product.py
│   ├── order.py
│   └── order_item.py
├── dao/                   # Lớp DAO: SQL thuần + CRUD cho từng bảng
│   ├── __init__.py
│   ├── base_dao.py        # Phần dùng chung: mở kết nối, commit, lấy kết quả
│   ├── user_dao.py        # UserDAO
│   ├── category_dao.py    # CategoryDAO
│   ├── product_dao.py     # ProductDAO
│   ├── order_dao.py       # OrderDAO
│   └── order_item_dao.py  # OrderItemDAO
├── tests/
│   └── test_dao.py        # Unit test cho DAO (không cần MySQL thật)
├── main.py                # Chạy thử CRUD của từng lớp DAO
├── schema.sql             # Script tạo CSDL eshop và 5 bảng
├── requirements.txt
├── .env.example           # Mẫu biến môi trường kết nối
└── README.md
```

Mỗi lớp DAO đều cài đặt đầy đủ các phương thức:

- `get_all()` — lấy tất cả bản ghi
- `get_by_id(id)` — lấy một bản ghi theo id (`None` nếu không tồn tại)
- `insert(entity)` — thêm mới, trả về id vừa tạo và gán vào đối tượng
- `update(entity)` — cập nhật theo id, trả về `True` nếu có dòng được sửa
- `delete(id)` — xóa theo id, trả về `True` nếu có dòng bị xóa

Ngoài ra còn có một số hàm tra cứu theo khóa ngoại:
`UserDAO.get_by_email()`, `ProductDAO.get_by_category_id()`,
`OrderDAO.get_by_user_id()`, `OrderItemDAO.get_by_order_id()`.

## Cài đặt và chạy

Yêu cầu: Python 3.10+ và MySQL Server đang chạy.

1. Tạo cơ sở dữ liệu và các bảng:

   ```bash
   mysql -u root -p < schema.sql
   ```

2. Cài thư viện kết nối:

   ```bash
   pip install -r requirements.txt
   ```

3. Đặt thông tin kết nối qua biến môi trường (bỏ qua nếu dùng mặc định
   `localhost:3306`, user `root`, mật khẩu rỗng, CSDL `eshop`):

   ```bash
   export DB_HOST=localhost
   export DB_PORT=3306
   export DB_USER=root
   export DB_PASSWORD=mat_khau_cua_ban
   export DB_NAME=eshop
   ```

   Trên Windows (PowerShell): `$env:DB_PASSWORD = "mat_khau_cua_ban"`.

4. Chạy chương trình thử nghiệm CRUD:

   ```bash
   python main.py
   ```

   Chương trình sẽ thêm dữ liệu mẫu cho cả 5 bảng, đọc lại, cập nhật,
   rồi xóa theo thứ tự ngược khóa ngoại để CSDL trở về trạng thái ban đầu.

## Ví dụ sử dụng DAO

```python
from decimal import Decimal

from dao.product_dao import ProductDAO
from models.product import Product

product_dao = ProductDAO()

# Thêm mới (category_id = 1 phải tồn tại trước)
product = Product(name="iPhone 15", price=Decimal("20000000"),
                  quantity=10, category_id=1)
new_id = product_dao.insert(product)

# Đọc dữ liệu
found = product_dao.get_by_id(new_id)
all_products = product_dao.get_all()

# Cập nhật và xóa
found.quantity = 8
product_dao.update(found)
product_dao.delete(found.id)
```

## Kiểm thử

Unit test dùng kết nối giả lập nên không cần MySQL thật:

```bash
python -m unittest discover -s tests -v
```

## Lưu ý

- Không bao giờ nối chuỗi giá trị của người dùng vào câu SQL; luôn dùng
  tham số `%s` như trong các lớp DAO.
- Cột `users.password` chỉ nên lưu mật khẩu đã băm (hash). Theo lược đồ
  đề bài cột này dài 45 ký tự; trong ứng dụng thực tế nên mở rộng thành
  `VARCHAR(255)` để chứa được các thuật toán băm hiện đại như bcrypt/Argon2.
- Khi xóa dữ liệu cần tôn trọng khóa ngoại: xóa `order_items` trước
  `orders`/`products`, xóa `products` trước `categories`,
  xóa `orders` trước `users`.
