import os

import mysql.connector

from app.core.config import settings

USE_SSL = os.getenv("DB_SSL", "false").lower() == "true"


def get_db():
    options = {}
    if USE_SSL:
        options["ssl_disabled"] = False

    connection = mysql.connector.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        database=settings.db_name,
        **options,
    )
    try:
        yield connection
    finally:
        connection.close()