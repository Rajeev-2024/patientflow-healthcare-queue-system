from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token
from app.db.connection import get_db

bearer_scheme = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    connection=Depends(get_db),
) -> dict:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise unauthorized

    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError):
        raise unauthorized

    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT user_id, clinic_id, full_name, email, role "
        "FROM users WHERE user_id = %s AND is_active = TRUE",
        (user_id,),
    )
    user = cursor.fetchone()
    cursor.close()

    if user is None:
        raise unauthorized
    return user

def require_role(*allowed_roles: str):
    def checker(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to do this",
            )
        return current_user

    return checker

def get_current_patient(
    current_user: dict = Depends(require_role("patient")),
    connection=Depends(get_db),
) -> dict:
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT patient_id, clinic_id, full_name, phone FROM patients WHERE user_id = %s",
        (current_user["user_id"],),
    )
    patient = cursor.fetchone()
    cursor.close()

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="No patient record is linked to this account",
        )
    return patient