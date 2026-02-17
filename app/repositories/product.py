"""Product repository for database operations."""

from typing import List
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.product import Product
from app.repositories.base import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """Repository for product-specific database operations."""
    
    __slots__ = ()
    
    def __init__(self, db: AsyncSession):
        """Initialize product repository."""
        super().__init__(Product, db)
    
    async def get_by_category(self, category: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Get products by category."""
        result = await self.db.execute(
            select(Product)
            .where(Product.category == category, Product.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def search_products(self, query: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Search products by name or description."""
        search_pattern = f"%{query}%"
        result = await self.db.execute(
            select(Product)
            .where(
                or_(
                    Product.name.ilike(search_pattern),
                    Product.description.ilike(search_pattern)
                ),
                Product.is_active == True
            )
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_active_products(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """Get all active products."""
        result = await self.db.execute(
            select(Product)
            .where(Product.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
