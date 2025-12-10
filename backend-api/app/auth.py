"""Azure AD authentication middleware."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from typing import Optional
import httpx

from app.config import get_settings
from app.schemas import UserRole

settings = get_settings()
security = HTTPBearer()


class AuthenticatedUser:
    """Represents an authenticated user."""
    
    def __init__(self, user_id: str, email: str, name: str, roles: list[str]):
        self.user_id = user_id
        self.email = email
        self.name = name
        self.roles = roles
    
    def has_role(self, role: UserRole) -> bool:
        """Check if user has a specific role."""
        return role.value in self.roles
    
    def is_admin(self) -> bool:
        """Check if user is admin."""
        return self.has_role(UserRole.ADMIN)
    
    def is_reviewer(self) -> bool:
        """Check if user can review detections."""
        return self.has_role(UserRole.ADMIN) or self.has_role(UserRole.REVIEWER)


async def get_azure_ad_public_keys():
    """Fetch Azure AD public keys for token validation."""
    # Cache this in production
    url = f"https://login.microsoftonline.com/{settings.azure_ad_tenant_id}/discovery/v2.0/keys"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()


async def verify_token(token: str) -> dict:
    """Verify and decode Azure AD JWT token."""
    try:
        # In production, verify signature with Azure AD public keys
        # For now, decode without verification (ONLY FOR DEVELOPMENT)
        # TODO: Implement proper signature verification
        
        unverified_header = jwt.get_unverified_header(token)
        
        # Decode token
        payload = jwt.decode(
            token,
            key="",  # TODO: Use public key from Azure AD
            options={"verify_signature": False},  # MUST CHANGE IN PRODUCTION
            audience=settings.azure_ad_client_id,
        )
        
        return payload
        
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> AuthenticatedUser:
    """
    Dependency to get current authenticated user.
    
    Usage:
        @app.get("/protected")
        def protected_route(user: AuthenticatedUser = Depends(get_current_user)):
            ...
    """
    token = credentials.credentials
    
    # Verify token
    payload = await verify_token(token)
    
    # Extract user information
    user_id = payload.get("oid")  # Azure AD object ID
    email = payload.get("preferred_username") or payload.get("email")
    name = payload.get("name")
    roles = payload.get("roles", [])
    
    if not user_id or not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    return AuthenticatedUser(
        user_id=user_id,
        email=email,
        name=name,
        roles=roles,
    )


def require_role(required_role: UserRole):
    """
    Dependency to require specific role.
    
    Usage:
        @app.delete("/items/{id}")
        def delete_item(
            id: int,
            user: AuthenticatedUser = Depends(require_role(UserRole.ADMIN))
        ):
            ...
    """
    async def role_checker(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if not user.has_role(required_role) and not user.is_admin():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {required_role.value}",
            )
        return user
    
    return role_checker


# Convenience dependencies
require_admin = require_role(UserRole.ADMIN)
require_reviewer = require_role(UserRole.REVIEWER)
