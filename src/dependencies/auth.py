# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from sqlalchemy.ext.asyncio import AsyncSession
#
# from src.apps.user.model import User
# from src.apps.user.service import UserService
# from src.core.security import decode_access_token
# from src.dependencies.database import get_db
#
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/super_admin/login")  # URL to login endpoint
#
#
# async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
#     username = decode_access_token(token)
#     if not username:
#         raise credentials_exception
#     service = UserService(db)
#     user = await service.get_user_by_username(username=username)
#     if not user:
#         raise credentials_exception
#     return user
#
#
# async def admin_required(_current_user: User = Depends(get_current_user)) -> User:
#     """Dependency to check if the current user is an admin"""
#     if not _current_user or _current_user.is_superuser is False:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Недостаточно прав для выполнения операции!"  # "Insufficient privileges to perform this operation!"
#         )
#     return _current_user

from fastapi import Request, HTTPException, status
from jose import JWTError, jwt
from typing import Dict, Any
from src.core.config import settings


async def get_current_user_data(request: Request) -> Dict[str, Any]:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization header missing or invalid")
    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid token: {e}")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not decode token")
    if not isinstance(payload, dict):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    user_id = payload.get("sub") or payload.get("user_id") or payload.get("id") or payload.get("userId")
    if user_id is not None:
        payload.setdefault("id", user_id)
    return payload

async def get_current_user_id(request: Request) -> int:
    payload = await get_current_user_data(request)
    user_id = payload.get("id")
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User id not found in token")
    try:
        return int(user_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user id in token")
