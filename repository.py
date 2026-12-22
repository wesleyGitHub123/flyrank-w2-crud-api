import os, psycopg
from pathlib import Path
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()                                  # reads .env into environment variables
URL = os.environ["DATABASE_URL"]               # crashes loudly if missing: good

def init_db():  
    with psycopg.connect(URL) as conn:
        sql_path = Path(__file__).resolve().parent / "init.sql"
        sql = sql_path.read_text(encoding="utf-8")
        conn.execute(sql)
    return None

def get_all_tasks():
    with psycopg.connect(URL, row_factory=dict_row) as conn:
        return conn.execute("SELECT * FROM tasks").fetchall()

def get_task(id):
    with psycopg.connect(URL, row_factory=dict_row) as conn:
        return conn.execute("SELECT * FROM tasks WHERE id = %s", (id,)).fetchone()

def create_task(title, description):
    with psycopg.connect(URL, row_factory=dict_row) as conn:
        return conn.execute("INSERT INTO tasks (title, description, done) VALUES (%s, %s, %s) RETURNING *", (title, description, False)).fetchone() 

def delete_task(id):
    with psycopg.connect(URL, row_factory=dict_row) as conn:
            return conn.execute("DELETE FROM tasks WHERE id = %s RETURNING *", (id,)).fetchone()

def update_task(id, title, done):
     with psycopg.connect(URL, row_factory=dict_row) as conn:
                return conn.execute("UPDATE tasks SET title =  COALESCE (%s, title), done = COALESCE (%s, done) WHERE id = %s RETURNING *", (title, done, id)).fetchone()
    
    