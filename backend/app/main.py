from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db

app = FastAPI(title="PatientFlow API", version="0.1.0")


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        clinics = db.execute(text("SELECT COUNT(*) FROM clinics")).scalar()
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database connection failed")

    return {"status": "ok", "database": "connected", "clinics": clinics}


# from fastapi import Depends, FastAPI, HTTPException: FastAPI creates the app. Depends means "run this helper first and give me its result". HTTPException sends an error like 503.
# from sqlalchemy import text: lets us write a small piece of plain SQL.
# from sqlalchemy.exc import SQLAlchemyError: the error type raised when the database has a problem.
# from sqlalchemy.orm import Session: the type of a database session.
# from app.db.session import get_db: our helper from session.py that gives each request a database session.
# app = FastAPI(title=..., version=...): creates the app. The title and version show on the /docs page.
# @app.get("/health"): "when someone opens the URL /health, run the function below".
# def health(db: Session = Depends(get_db)): the function for that URL. FastAPI calls get_db() first and passes the session in as db.
# try:: try the database query.
# clinics = db.execute(text("SELECT COUNT(*) FROM clinics")).scalar(): asks MySQL how many clinics exist. .scalar() gives back just that one number.
# except SQLAlchemyError:: if the database had a problem, jump here instead of crashing.
# raise HTTPException(status_code=503, ...): sends a "service unavailable" error with a message.
# return {"status": "ok", ...}: if everything worked, sends back a small answer, which FastAPI turns into JSON.
