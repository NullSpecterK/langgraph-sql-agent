import sqlite3
import tempfile
import time
from pathlib import Path

SCHEMA = '''
CREATE TABLE Cliente(id INTEGER PRIMARY KEY,nome TEXT);
CREATE TABLE Filme(id INTEGER PRIMARY KEY,titulo TEXT);
CREATE TABLE ItemLocacao(cliente_id INTEGER,filme_id INTEGER,valor REAL);
INSERT INTO Cliente VALUES(1,'Cliente A'),(2,'Cliente B');
INSERT INTO Filme VALUES(1,'Filme A'),(2,'Filme B');
INSERT INTO ItemLocacao VALUES(1,2,8),(2,1,6);
'''


def run(query):
    # Uma base nova e isolada para cada consulta de demonstração.
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "demo.sqlite"
        seed = sqlite3.connect(path)
        try:
            seed.executescript(SCHEMA)
        finally:
            seed.close()
        conn = sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=0.1)
        try:
            conn.execute("PRAGMA query_only=ON")
            conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 16384)
            conn.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 4096)
            conn.setlimit(sqlite3.SQLITE_LIMIT_COLUMN, 24)
            allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ}
            functions = {"avg","sum","total","min","max","count","round","like","lower","upper","strftime","date","coalesce"}
            def permit(action, arg, name, database, trigger):
                if action in allowed or (action == sqlite3.SQLITE_FUNCTION and name in functions):
                    return sqlite3.SQLITE_OK
                return sqlite3.SQLITE_DENY
            conn.set_authorizer(permit)
            deadline = time.monotonic()+0.25
            conn.set_progress_handler(lambda: time.monotonic()>deadline, 500)
            return str(conn.execute(query).fetchmany(50))[:8192]
        finally:
            conn.close()


if __name__ == "__main__":
    print(run("SELECT * FROM Cliente"))
