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
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "patientflow"

    jwt_secret: str = "dev-only-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()