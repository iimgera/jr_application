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
