import os
from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_PASSWORD = os.getenv("DB_PASSWORD")
USER = os.getenv("USER")
HOST = os.getenv("HOST")
PORT = os.getenv("DB_PORT")