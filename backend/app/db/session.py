# ---------------------------------------------------------------
# session.py
# USE: opens the connection to MySQL and gives every request its
#      own session (a short conversation with the database).
# WHY: Python and MySQL are separate programs, so something must
#      connect them and close the connection afterwards.
# ---------------------------------------------------------------

# sqlalchemy = package that lets Python talk to the database
#   create_engine -> makes the main connection to MySQL
#   sessionmaker  -> makes a factory that creates sessions
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Our settings object from config.py (gives us the database address)
from app.core.config import settings

# ENGINE = the connection manager to MySQL.
# Uses the address from your .env file.
# pool_pre_ping=True -> check an old connection is still alive
#                       before using it (avoids random errors).
engine = create_engine(settings.database_url, pool_pre_ping=True)

# SESSION FACTORY = creates one session per request.
#   bind=engine           -> use the connection above
#   autoflush=False       -> don't send changes to MySQL until we say so
#   expire_on_commit=False-> keep objects readable after saving
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


# FastAPI calls this function for every request that needs the database.
def get_db():
    db = SessionLocal()      # open a new session for this request
    try:
        yield db             # hand it to the request code
    finally:
        db.close()           # ALWAYS close it, even if an error happened