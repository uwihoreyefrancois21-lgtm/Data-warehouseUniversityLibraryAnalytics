import os
from getpass import getpass

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

password = os.environ.get("LIBRARY_DW_PASSWORD") or getpass("PostgreSQL password: ")
url = URL.create("postgresql+psycopg2", username="postgres", password=password,
                 host="localhost", port=5432, database="library_dw")
engine = create_engine(url)

with engine.connect() as conn:
    print(conn.execute(text("SELECT current_database(), inet_server_port(), current_user")).one())
    print("rows:", conn.execute(text("SELECT COUNT(*) FROM fact_library_usage")).scalar())
engine.dispose()