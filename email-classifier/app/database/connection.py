from app.config import DB_NAME,DB_PASSWORD,DB_PORT,DB_HOST,DB_USER


import psycopg

def get_connection():
    conn = psycopg.connect(
        dbname=DB_NAME,
        password=DB_PASSWORD,
        user=DB_USER,
        host=DB_HOST,
        port=DB_PORT,
    )
    
    return conn

# get_connection()



