import mysql.connector

from app.core.config import settings


def get_db():
    connection = mysql.connector.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        database=settings.db_name,
    )
    try:
        yield connection
    finally:
        connection.close()