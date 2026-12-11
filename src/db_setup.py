
import sqlite3
from pathlib import Path

# Project database path
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "car_showroom.db"


def create_database():
    """Create the Car Showroom database and sales table."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS showroom_sales (
            sale_id INTEGER PRIMARY KEY,
            sale_date TEXT,
            customer_name TEXT,
            customer_age INTEGER,
            gender TEXT,
            customer_city TEXT,
            car_brand TEXT,
            car_model TEXT,
            car_year INTEGER,
            car_category TEXT,
            fuel_type TEXT,
            transmission TEXT,
            color TEXT,
            ex_showroom_price REAL,
            discount REAL,
            final_price REAL,
            payment_mode TEXT,
            salesperson TEXT,
            branch TEXT,
            sale_status TEXT
        )
    """)

    connection.commit()
    connection.close()

    print("Car Showroom database created successfully!")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    create_database()
