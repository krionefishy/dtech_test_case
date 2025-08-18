import yaml
from pathlib import Path


class Settings:
    DATABASE_URL: str = None 
    LOGGING_LEVEL: str = "INFO"
    SECRET_KEY: str = None 
    ALGORITHM: str = "HS256"


def setup_config(config_path: str = "config.yaml") -> Settings:
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    

    with open(config_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    database = data.get("database")

    if not database:
        raise ValueError("Missing 'database' params")
    host = database["host"]
    port = database["port"]
    user = database["user"]
    password = database["password"]
    db_name = database["database"]

    Settings.DATABASE_URL = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}"

    Settings.LOGGING_LEVEL = data.get("logging", {}).get("level", "INFO")
    if Settings.LOGGING_LEVEL not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
        Settings.LOGGING_LEVEL = "INFO"
    
    Settings.SECRET_KEY = data.get("jwt", {}).get("secret_key","")

    if Settings.SECRET_KEY is None:
        raise ValueError("Missing secret key")
    
    return Settings