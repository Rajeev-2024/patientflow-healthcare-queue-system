from datetime import date

import mysql.connector
from fastapi import APIRouter, Depends, HTTPException

from app.core.deps import get_current_patient
from app.db.connection import get_db
from app.schemas.queue import MyTokenOut
from app.services.queue import count_ahead

router = APIRouter(prefix="/patient", tags=["Patient"])


@router.get("/token", response_model=MyTokenOut)
def my_token(
    patient: dict = Depends(get_current_patient),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT t.queue_id, t.appointment_id, t.doctor_id, t.token_number, "
            "t.priority, t.status "
            "FROM tokens t JOIN queues q ON q.queue_id = t.queue_id "
            "WHERE t.patient_id = %s AND q.queue_date = %s "
            "AND t.status IN ('Waiting', 'Called', 'Serving') "
            "ORDER BY t.token_id DESC LIMIT 1",
            (patient["patient_id"], date.today()),
        )
        token = cursor.fetchone()
        if token is None:
            cursor.close()
            raise HTTPException(status_code=404, detail="You have no active token today")

        doctor_id = token["doctor_id"]
        if doctor_id is None and token["appointment_id"] is not None:
            cursor.execute(
                "SELECT doctor_id FROM appointments WHERE appointment_id = %s",
                (token["appointment_id"],),
            )
            appointment = cursor.fetchone()
            if appointment is not None:
                doctor_id = appointment["doctor_id"]

        doctor_name = None
        room_name = None
        if doctor_id is not None:
            cursor.execute(
                "SELECT u.full_name AS doctor_name, d.room_name "
                "FROM doctors d JOIN users u ON u.user_id = d.user_id "
                "WHERE d.doctor_id = %s",
                (doctor_id,),
            )
            doctor = cursor.fetchone()
            if doctor is not None:
                doctor_name = doctor["doctor_name"]
                room_name = doctor["room_name"]

        people_ahead = 0
        if token["status"] == "Waiting":
            people_ahead = count_ahead(
                cursor, token["queue_id"], token["priority"], token["token_number"]
            )

        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Could not load your token")

    return {
        "token_number": token["token_number"],
        "status": token["status"],
        "priority": token["priority"],
        "people_ahead": people_ahead,
        "doctor_name": doctor_name,
        "room_name": room_name,
    }