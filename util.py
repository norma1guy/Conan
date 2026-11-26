
import psycopg2
import traceback



def connect_to_db(dbname: str, user: str) -> bool:

    try : 
        conn = psycopg2.connect(f"dbname={dbname} user={user}")
        cursor = conn.cursor()
        return cursor
    except Exception:
        traceback.print_exc()











