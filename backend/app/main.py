import mysql.connector
from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, patients, doctors, appointments, queue
from app.routers import patient_portal

from app.db.connection import get_db

from app.websockets.manager import manager

app = FastAPI(title="PatientFlow API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_origin_regex=r"http://(192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+):5173",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(appointments.router)
app.include_router(queue.router)
app.include_router(patient_portal.router)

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


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)