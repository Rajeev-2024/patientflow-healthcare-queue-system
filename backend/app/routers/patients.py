import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps import require_role
from app.db.connection import get_db
from app.schemas.patient import PatientCreate, PatientOut

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(
    data: PatientCreate,
    current_user: dict = Depends(require_role("admin", "reception")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "INSERT INTO patients "
            "(clinic_id, full_name, phone, date_of_birth, gender, address, emergency_contact) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (
                current_user["clinic_id"],
                data.full_name,
                data.phone,
                data.date_of_birth,
                data.gender,
                data.address,
                data.emergency_contact,
            ),
        )
        connection.commit()
        new_id = cursor.lastrowid

        cursor.execute("SELECT * FROM patients WHERE patient_id = %s", (new_id,))
        patient = cursor.fetchone()
        cursor.close()
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not save patient")

    return patient

@router.get("",response_model=list[PatientOut])
def search_patients(
    q: str,
    current_user: dict = Depends(require_role("admin", "reception", "doctor")),
    connection=Depends(get_db),
):
    pattern = f"%{q}%"

    try:
        cursor=connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM patients "
            "WHERE clinic_id=%s AND (full_name LIKE %s OR phone LIKE %s) "
            "LIMIT 20",
            (current_user["clinic_id"],pattern,pattern)
        )
        patients=cursor.fetchall()
        cursor.close()

    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="could not search patients")

    return patients

@router.get("/{patient_id}",response_model=PatientOut)
def get_patient(
    patient_id: int,
    current_user: dict =Depends(require_role("admin", "reception", "doctor")),
    connection=Depends(get_db),
):
    try:
        cursor=connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM patients "
            "WHERE clinic_id=%s AND patient_id=%s",
            (current_user["clinic_id"],patient_id),
        )
        patient=cursor.fetchone()
        cursor.close()
        if patient is None:
            raise HTTPException(status_code=404, detail="patient not found")
            
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="could not fetch patient")

    return patient
