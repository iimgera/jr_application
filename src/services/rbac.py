from typing import Dict
from fastapi import Request, HTTPException, status, Depends
import orjson
import requests
from src.core.config import settings
from jose import jwt, JWTError, ExpiredSignatureError
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

security = HTTPBearer()


def get_permission_data(token: str, code: str) -> requests.Response:
    url = f'{settings.USER_SERVICE_API}/check_permission_access'
    headers = {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json"
    }
    data = {
        "permission_code": code
    }
    try:
        response = requests.post(url, headers=headers, json=data)
    except requests.exceptions.ConnectionError:
        response = requests.Response()
        response.status_code = 408
        response.reason = 'Request Timeout'
        data = {'detail': 'Unable to connect to the Authentication Service.'}
        response.url = url
        response._content = orjson.dumps(data)
    except Exception:
        response = requests.Response()
        response.status_code = 503
        response.reason = 'Service Unavailable'
        data = {'detail': 'Authentication Service is not available at the moment.'}
        response.url = url
        response._content = orjson.dumps(data)
    return response


def extract_token(auth_header: str) -> str:
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing"
        )

    if auth_header.startswith("Bearer "):
        return auth_header.split(" ", 1)[1]

    return auth_header


def rbac(permission_code: str):
    async def checker(request: Request):
        auth_header = request.headers.get("Authorization")
        extract_token(auth_header)
        permission_data = get_permission_data(auth_header, permission_code)
        permission_data_json = permission_data.json()
        if (
                permission_data.status_code == 200
                and permission_data_json.get("has_access") is True
        ):
            request.state.user_data = permission_data_json
            return permission_data_json
        else:
            raise HTTPException(
                status_code=permission_data.status_code,
                detail=permission_data_json.get("detail")
            )

    return checker


async def candidate_only(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """
    Проверяет токен, is_staff=False и возвращает user_id и токен
    """
    token = extract_token(credentials.credentials)

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    if payload.get("is_staff") is not False:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Authorized as not candidate")

    user_id = payload.get("id")
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="user_id not found in token")
    return payload
