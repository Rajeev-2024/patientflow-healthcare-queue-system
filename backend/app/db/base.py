# ---------------------------------------------------------------
# base.py
# USE: creates the parent class ("Base") that every table class
#      will inherit from, e.g. class Patient(Base): ...
# WHY: SQLAlchemy needs to know which Python classes are database
#      tables. Inheriting from Base is how we tell it.
# ---------------------------------------------------------------

# sqlalchemy.orm = the part of SQLAlchemy that maps Python classes to tables
#   DeclarativeBase -> ready-made parent class used to declare tables
from sqlalchemy.orm import DeclarativeBase


# Our own parent class. It has no code inside (pass = "nothing to add"),
# because all its power comes from DeclarativeBase.
class Base(DeclarativeBase):
    pass