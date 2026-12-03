import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import create_access_token, hash_password, verify_password
from app.db.connection import get_db
from app.schemas.auth import LoginRequest, PatientRegister, TokenResponse, UserOut
from app.core.deps import get_current_user, require_role

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_patient(data: PatientRegister, connection=Depends(get_db)):
    try:
        if len(data.password.encode("utf-8")) > 72:
            raise HTTPException(status_code=400, detail="Password is too long (maximum 72 characters)")
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT user_id FROM users WHERE email = %s", (data.email,))
        if cursor.fetchone() is not None:
            raise HTTPException(status_code=409, detail="Email already registered")

        cursor.execute("SELECT clinic_id FROM clinics ORDER BY clinic_id LIMIT 1")
        clinic = cursor.fetchone()
        if clinic is None:
            raise HTTPException(status_code=503, detail="No clinic is set up yet")

        cursor.execute(
            "SELECT patient_id, user_id FROM patients "
            "WHERE clinic_id = %s AND phone = %s ORDER BY patient_id FOR UPDATE",
            (clinic["clinic_id"], data.phone),
        )
        patients = cursor.fetchall()

        for p in patients:
            if p["user_id"] is not None:
                raise HTTPException(
                    status_code=409,
                    detail="This phone number already has an account",
                )

        cursor.execute(
            "INSERT INTO users (clinic_id, full_name, email, password_hash, role) "
            "VALUES (%s, %s, %s, %s, 'patient')",
            (clinic["clinic_id"], data.full_name, data.email, hash_password(data.password)),
        )
        new_user_id = cursor.lastrowid

        if patients:
            cursor.execute(
                "UPDATE patients SET user_id = %s WHERE patient_id = %s",
                (new_user_id, patients[0]["patient_id"]),
            )
        else:
            cursor.execute(
                "INSERT INTO patients (clinic_id, user_id, full_name, phone) "
                "VALUES (%s, %s, %s, %s)",
                (clinic["clinic_id"], new_user_id, data.full_name, data.phone),
            )

        connection.commit()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=409, detail="Email or phone already registered")
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not register")

    return {"message": "Account created. You can now log in."}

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