import sqlite3
from typing import List, Tuple

class SQLiteDB:
    def __init__(self, path="data/local.db"):
        self.path = path
        # ensure dir
        import os
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self._create_tables()

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS cities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            state TEXT,
            country TEXT
        )
        """)
        self.conn.commit()

    def insert_city(self, city:str, state:str, country:str="Brasil"):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO cities (city,state,country) VALUES (?,?,?)", (city,state,country))
        self.conn.commit()
        return cur.lastrowid

    def list_cities(self) -> List[Tuple[int,str,str,str]]:
        cur = self.conn.cursor()
        cur.execute("SELECT id, city, state, country FROM cities ORDER BY city COLLATE NOCASE")
        return cur.fetchall()

    def find_city_by_name(self, city_name:str):
        cur = self.conn.cursor()
        cur.execute("SELECT id, city, state, country FROM cities WHERE city = ?", (city_name,))
        return cur.fetchone()
