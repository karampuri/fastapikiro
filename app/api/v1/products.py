"""Product endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.product import ProductRepository
from app.services.product import ProductService
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[ProductResponse])
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List products with optional filtering and pagination."""
    product_repo = ProductRepository(db)
    product_service = ProductService(product_repo)
    
    products = await product_service.get_products(
        skip=skip, 
        limit=limit, 
        category=category, 
        search=search
    )
    return products



@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get product by ID."""
    product_repo = ProductRepository(db)
    product_service = ProductService(product_repo)
    
    product = await product_service.get_product(product_id)
    return product


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new product (authentication required)."""
    product_repo = ProductRepository(db)
    product_service = ProductService(product_repo)
    
    product = await product_service.create_product(product_data)
    return product


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a product (authentication required)."""
    product_repo = ProductRepository(db)
    product_service = ProductService(product_repo)
    
    product = await product_service.update_product(product_id, product_data)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a product (authentication required)."""
    product_repo = ProductRepository(db)
    product_service = ProductService(product_repo)
    
    await product_service.delete_product(product_id)
