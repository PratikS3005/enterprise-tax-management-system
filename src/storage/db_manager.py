"""
Enterprise Tax Management System - Client Database Manager
"""

import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "tax_clients.db")

class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tax_clients (
            client_id INTEGER PRIMARY KEY AUTOINCREMENT,
            pan VARCHAR(10) UNIQUE NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            assessment_year VARCHAR(10) NOT NULL,
            gross_salary REAL NOT NULL,
            basic_salary REAL NOT NULL,
            actual_hra REAL DEFAULT 0,
            rent_paid REAL DEFAULT 0,
            sec_80c REAL DEFAULT 0,
            sec_80d REAL DEFAULT 0,
            sec_80nps REAL DEFAULT 0,
            sec_80tta REAL DEFAULT 0,
            recommended_regime VARCHAR(20),
            tax_savings REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()
        conn.close()

    def save_client(self, pan, name, email, ay, gross, basic, hra, rent, s80c, s80d, s80nps, s80tta, rec_regime, savings):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO tax_clients (pan, full_name, email, assessment_year, gross_salary, basic_salary, actual_hra, rent_paid, sec_80c, sec_80d, sec_80nps, sec_80tta, recommended_regime, tax_savings)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(pan) DO UPDATE SET
            full_name=excluded.full_name,
            email=excluded.email,
            gross_salary=excluded.gross_salary,
            basic_salary=excluded.basic_salary,
            actual_hra=excluded.actual_hra,
            rent_paid=excluded.rent_paid,
            sec_80c=excluded.sec_80c,
            sec_80d=excluded.sec_80d,
            sec_80nps=excluded.sec_80nps,
            sec_80tta=excluded.sec_80tta,
            recommended_regime=excluded.recommended_regime,
            tax_savings=excluded.tax_savings;
        """, (pan.upper(), name, email, ay, gross, basic, hra, rent, s80c, s80d, s80nps, s80tta, rec_regime, savings))
        conn.commit()
        conn.close()

    def fetch_all_clients(self):
        conn = self.get_connection()
        df = pd.read_sql_query("SELECT * FROM tax_clients ORDER BY client_id DESC", conn)
        conn.close()
        return df
