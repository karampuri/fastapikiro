"""Product service with business logic."""

from typing import List, Optional
from fastapi import HTTPException, status
from app.repositories.product import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate
from app.models.product import Product


class ProductService:
    """Service for product operations."""
    
    __slots__ = ('product_repo',)
    
    def __init__(self, product_repo: ProductRepository):
        """Initialize product service."""
        self.product_repo = product_repo
    
    async def create_product(self, product_data: ProductCreate) -> Product:
        """Create a new product."""
        product = Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            stock=product_data.stock,
            category=product_data.category,
            brand=product_data.brand,
            image_url=product_data.image_url
        )
        return await self.product_repo.create(product)
    
    async def get_product(self, product_id: int) -> Product:
        """Get product by ID."""
        product = await self.product_repo.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        return product
    
    async def get_products(
        self, 
        skip: int = 0, 
        limit: int = 100,
        category: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Product]:
        """Get products with optional filtering."""
        if category:
            return await self.product_repo.get_by_category(category, skip, limit)
        elif search:
            return await self.product_repo.search_products(search, skip, limit)
        else:
            return await self.product_repo.get_active_products(skip, limit)
    
    async def update_product(self, product_id: int, product_data: ProductUpdate) -> Product:
        """Update a product."""
        product = await self.get_product(product_id)
        
        update_data = product_data.model_dump(exclude_unset=True)
        updated_product = await self.product_repo.update(product, **update_data)
        
        return updated_product
    
    async def delete_product(self, product_id: int) -> bool:
        """Delete a product."""
        success = await self.product_repo.delete(product_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        return success
