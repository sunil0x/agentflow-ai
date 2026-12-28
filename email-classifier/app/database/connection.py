from app.config import DB_NAME,DB_PASSWORD,PORT,HOST,USER


import psycopg

def get_connection():
    conn = psycopg.connect(
        dbname=DB_NAME,
        password=DB_PASSWORD,
        user=USER,
        host=HOST,
        port=PORT,
    )
    print("connection success!")
    return conn

# get_connection()



