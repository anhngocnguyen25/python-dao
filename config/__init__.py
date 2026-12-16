"""Gói cấu hình của dự án."""

from config.database import DatabaseConfig, get_connection

__all__ = ["DatabaseConfig", "get_connection"]
