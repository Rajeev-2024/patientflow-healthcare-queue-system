import os

# Fake settings so the tests run on any computer, with no .env file and no database.
os.environ.setdefault("DB_HOST", "localhost")
os.environ.setdefault("DB_PORT", "3306")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("DB_NAME", "patientflow_test")
os.environ.setdefault("JWT_SECRET", "test-secret-with-at-least-32-characters-long")