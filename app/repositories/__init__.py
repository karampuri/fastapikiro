"""Repository layer for data access."""

from app.repositories.user import UserRepository
from app.repositories.product import ProductRepository

__all__ = ["UserRepository", "ProductRepository"]
