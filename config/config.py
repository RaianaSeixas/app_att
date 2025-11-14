import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    aws_region: str = "us-east-1"
    db_path: str = os.path.join(os.path.dirname(__file__), "..", "database", "ml_system.db")
    model_dir: str = os.path.join(os.path.dirname(__file__), "..", "models")
    model_name: str = "random_forest"
    model_version: str = "v1"
    model_path: str = os.path.join(model_dir, "model.pkl")
    encoders_path: str = os.path.join(model_dir, "encoders.pkl")
    x_test_path: str = os.path.join(model_dir, "X_test.json")
    y_test_path: str = os.path.join(model_dir, "y_test.pkl")

settings = Settings()
