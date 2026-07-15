import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME")
DEBUG = os.getenv("DEBUG") == "True"
LOG_LEVEL = os.getenv("LOG_LEVEL")
PORT = int(os.getenv("PORT"))
APP_VERSION = os.getenv("APP_VERSION")