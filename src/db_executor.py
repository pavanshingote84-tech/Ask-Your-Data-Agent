
import sqlite3
from pathlib import Path

from src.sql_guard import validate_sql

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "car_showroom.db"


def execute_query(query):
    """
    Execute a validated SQL query using read-only access.
    Return results as column names and rows.
    """

    # Validate SQL query
    is_valid, message = validate_sql(query)

    if not is_valid:
        raise ValueError(message)

    # Open database in read-only mode
    db_uri = f"{DB_PATH.as_uri()}?mode=ro"

    connection = sqlite3.connect(
        db_uri,
        uri=True
    )

    try:
        cursor = connection.cursor()
        cursor.execute(query)

        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()

        return columns, rows

    finally:
        connection.close()


if __name__ == "__main__":

    test_query = """
    SELECT car_brand, COUNT(*) AS total_sales
    FROM showroom_sales
    WHERE sale_status = 'Completed'
    GROUP BY car_brand
    ORDER BY total_sales DESC
    LIMIT 5
    """

    columns, rows = execute_query(test_query)

    print("Columns:", columns)
    print("\nQuery Results:")

    for row in rows:
        print(row)
