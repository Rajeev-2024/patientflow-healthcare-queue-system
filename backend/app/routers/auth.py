import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import create_access_token, verify_password
from app.db.connection import get_db
from app.schemas.auth import LoginRequest, TokenResponse, UserOut
from app.core.deps import get_current_user, require_role

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, connection=Depends(get_db)):
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT user_id, clinic_id, full_name, email, password_hash, role "
            "FROM users WHERE email = %s AND is_active = TRUE",
            (data.email,),
        )
        user = cursor.fetchone()
        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Database query failed")

    if user is None or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(user["user_id"], user["role"], user["clinic_id"])

    return TokenResponse(
        access_token=token,
        user=UserOut(
            user_id=user["user_id"],
            clinic_id=user["clinic_id"],
            full_name=user["full_name"],
            email=user["email"],
            role=user["role"],
        ),
    )

@router.get("/me", response_model=UserOut)
def me(current_user: dict = Depends(get_current_user)):
    return current_user

