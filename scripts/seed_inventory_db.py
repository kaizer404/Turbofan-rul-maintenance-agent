"""Seed script to populate mock_inventory.sqlite with sample spare parts data."""

import sqlite3
from pathlib import Path
from src.config import DB_PATH

def seed_db():
    print(f"Seeding SQLite database at {DB_PATH}...")
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        part_id TEXT PRIMARY KEY,
        part_name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_cost REAL NOT NULL
    );
    """)
    
    sample_parts = [
        ("HPT-BLADE-KIT", "High Pressure Turbine Blade Set", 12, 4500.00),
        ("LPC-BEARING-ASSY", "Low Pressure Compressor Bearing", 4, 1200.00),
        ("FAN-STATOR-VANES", "Fan Stator Vane Assembly", 8, 3200.00),
        ("FUEL-NOZZLE-SET", "Combustor Fuel Injector Nozzles", 20, 850.00)
    ]
    
    cursor.executemany("""
    INSERT OR REPLACE INTO inventory (part_id, part_name, quantity, unit_cost)
    VALUES (?, ?, ?, ?);
    """, sample_parts)
    
    conn.commit()
    conn.close()
    print("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_db()
