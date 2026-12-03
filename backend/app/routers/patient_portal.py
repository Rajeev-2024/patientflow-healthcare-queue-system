from datetime import date

import mysql.connector
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.deps import require_role
from app.db.connection import get_db

router = APIRouter(prefix="/patient", tags=["Patient portal"])


class MyTokenOut(BaseModel):
    token_number: int
    status: str
    priority: str
    people_ahead: int
    doctor_name: str | None = None
    room_name: str | None = None


@router.get("/token", response_model=MyTokenOut)
def my_token(
    current_user: dict = Depends(require_role("patient")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        # 1. today's active token of the patient linked to this login
        cursor.execute(
            "SELECT t.token_id, t.queue_id, t.token_number, t.priority, t.status, "
            "u.full_name AS doctor_name, d.room_name "
            "FROM tokens t "
            "JOIN queues q ON q.queue_id = t.queue_id "
            "JOIN patients p ON p.patient_id = t.patient_id "
            "LEFT JOIN doctors d ON d.doctor_id = t.doctor_id "
            "LEFT JOIN users u ON u.user_id = d.user_id "
            "WHERE p.user_id = %s AND q.queue_date = %s "
            "AND t.status IN ('Waiting', 'Called', 'Serving') "
            "ORDER BY t.token_id DESC LIMIT 1",
            (current_user["user_id"], date.today()),
        )
        token = cursor.fetchone()
        if token is None:
            cursor.close()
            raise HTTPException(status_code=404, detail="No active token today")

        # 2. how many waiting tokens will be called before this one
        people_ahead = 0
        if token["status"] == "Waiting":
            cursor.execute(
                "SELECT COUNT(*) AS ahead FROM tokens "
                "WHERE queue_id = %s AND status = 'Waiting' "
                "AND (priority > %s OR (priority = %s AND token_number < %s))",
                (token["queue_id"], token["priority"], token["priority"], token["token_number"]),
            )
            people_ahead = cursor.fetchone()["ahead"]

        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Could not load your token")

    return {
        "token_number": token["token_number"],
        "status": token["status"],
        "priority": token["priority"],
        "people_ahead": people_ahead,
        "doctor_name": token["doctor_name"],
        "room_name": token["room_name"],
    }