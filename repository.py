import os, psycopg
from dotenv import load_dotenv

load_dotenv()                                  # reads .env into environment variables
URL = os.environ["DATABASE_URL"]               # crashes loudly if missing: good

def init_db():  
    with psycopg.connect(URL) as conn:             # leaving the with-block = commit + close
        conn.execute("CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title TEXT, description TEXT, done BOOLEAN)")
        n = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if n == 0:
            conn.execute("INSERT INTO tasks (title, description, done) VALUES (%s, %s, %s)", ("Task1", "Buy Milk", False))
            conn.execute("INSERT INTO tasks (title, description, done) VALUES (%s, %s, %s)", ("Task2", "Buy Eggs", False))
            conn.execute("INSERT INTO tasks (title, description, done) VALUES (%s, %s, %s)", ("Task3", "Buy Flour", False))
    return None