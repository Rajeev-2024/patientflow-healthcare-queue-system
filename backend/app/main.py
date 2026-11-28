import mysql.connector
from fastapi import Depends, FastAPI, HTTPException

from app.routers import auth, patients, doctors, appointments

from app.db.connection import get_db

app = FastAPI(title="PatientFlow API", version="0.1.0")

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(appointments.router)

@app.get("/health")
def health(connection=Depends(get_db)):
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM clinics")
        clinics = cursor.fetchone()[0]
        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Database query failed")

    return {"status": "ok", "database": "connected", "clinics": clinics}