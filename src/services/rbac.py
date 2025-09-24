from fastapi import Request, HTTPException, status
import orjson
import requests
from src.core.config import settings


def get_permission_data(token: str, code: str) -> requests.Response:
    url = f'{settings.USER_SERVICE_API}/check_permission_access'
    headers = {
        "Authorization": token,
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


def rbac(permission_code: str):
    async def checker(request: Request):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header missing or invalid"
            )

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
