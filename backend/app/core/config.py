# ---------------------------------------------------------------
# config.py
# USE: the one place where the app reads its settings from the
#      .env file (database address, JWT secret, login time).
# WHY: so passwords are never written inside the code.
# ---------------------------------------------------------------

# pydantic_settings = package that reads settings from a .env file
#   BaseSettings       -> ready-made class that loads settings
#   SettingsConfigDict -> lets us say HOW to load them
from pydantic_settings import BaseSettings, SettingsConfigDict


# Our own class. It inherits everything from BaseSettings.
# Each line below is one setting.
# The text after "=" is a fallback, used only if .env doesn't have it.
class Settings(BaseSettings):
    # Address of the MySQL database (user, password, host, port, database name)
    database_url: str = "mysql+pymysql://root:password@localhost:3306/patientflow"

    # Secret "stamp" that makes login tokens valid. Only the server knows it.
    jwt_secret: str = "dev-only-secret-change-me"

    # The method used to stamp the tokens. HS256 is the standard choice.
    jwt_algorithm: str = "HS256"

    # How long a login lasts, in minutes (480 minutes = 8 hours)
    jwt_expire_minutes: int = 480

    # How to load: read the file called ".env",
    # and ignore any extra lines we don't know about.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Create ONE settings object. Other files import it and use it,
# for example:  settings.database_url
settings = Settings()