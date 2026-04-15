import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME", "BBVA AI Security Validation Platform")
    ENV = os.getenv("ENV", "dev")
    PROJECT_ENDPOINT_STRING = os.getenv("PROJECT_ENDPOINT_STRING", "")
    MODEL_DEPLOYMENT_NAME = os.getenv("MODEL_DEPLOYMENT_NAME", "gpt-4o-mini")
    ALLOW_LOCAL_FAKE_AGENT = os.getenv("ALLOW_LOCAL_FAKE_AGENT", "true").lower() == "true"
    REPORTS_DIR = os.getenv("REPORTS_DIR", "../reports")
    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")


settings = Settings()
