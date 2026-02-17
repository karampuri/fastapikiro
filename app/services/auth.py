"""Authentication service with business logic."""

from typing import Optional, Dict
from datetime import timedelta
from fastapi import HTTPException, status
from jose import JWTError, jwt
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate
from app.models.user import User
from app.utils.security import (
    verify_password, 
    get_password_hash, 
    create_access_token,
    create_refresh_token
)
from app.config import get_settings

settings = get_settings()


class AuthService:
    """Service for authentication operations."""
    
    __slots__ = ('user_repo',)
    
    def __init__(self, user_repo: UserRepository):
        """Initialize auth service."""
        self.user_repo = user_repo
    
    async def register_user(self, user_data: UserCreate) -> User:
        """Register a new user."""
        existing_user = await self.user_repo.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        hashed_password = get_password_hash(user_data.password)
        user = await self.user_repo.create_user(
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name
        )
        
        return user
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = await self.user_repo.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        if not user.is_active:
            return None
        return user
    
    def create_tokens(self, user: User) -> Dict[str, str]:
        """Create access and refresh tokens for user."""
        token_data = {"sub": user.email, "user_id": user.id}
        
        access_token = create_access_token(
            data=token_data,
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        refresh_token = create_refresh_token(data=token_data)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    async def refresh_access_token(self, refresh_token: str) -> Dict[str, str]:
        """Create new access token from refresh token."""
        try:
            payload = jwt.decode(
                refresh_token, 
                settings.secret_key, 
                algorithms=[settings.algorithm]
            )
            email: str = payload.get("sub")
            token_type: str = payload.get("type")
            
            if email is None or token_type != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
            
            user = await self.user_repo.get_by_email(email)
            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )
            
            token_data = {"sub": user.email, "user_id": user.id}
            access_token = create_access_token(
                data=token_data,
                expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
            )
            
            return {
                "access_token": access_token,
                "token_type": "bearer"
            }
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
