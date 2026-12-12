
import sqlite3
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "car_showroom.db"

COLUMNS = [
    "sale_id",
    "sale_date",
    "customer_name",
    "customer_age",
    "gender",
    "customer_city",
    "car_brand",
    "car_model",
    "car_year",
    "car_category",
    "fuel_type",
    "transmission",
    "color",
    "ex_showroom_price",
    "discount",
    "final_price",
    "payment_mode",
    "salesperson",
    "branch",
    "sale_status",
]


def get_connection():
    """Connect to the SQLite database."""
    return sqlite3.connect(DB_PATH)


def get_all_sales():
    """Fetch all sales records."""
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM showroom_sales ORDER BY sale_id DESC"
        )
        return [dict(row) for row in cursor.fetchall()]


def add_sale(data):
    """Add a new sale record."""
    if not isinstance(data, dict):
        raise ValueError("Data must be provided as a dictionary.")

    if "sale_id" not in data or not data["sale_id"]:
        raise ValueError("Sale ID is required.")

    if "sale_date" not in data or not data["sale_date"]:
        raise ValueError("Sale date is required.")

    if "customer_name" not in data or not data["customer_name"]:
        raise ValueError("Customer name is required.")

    unknown = set(data.keys()) - set(COLUMNS)
    if unknown:
        raise ValueError(f"Invalid columns: {unknown}")

    columns = list(data.keys())
    placeholders = ", ".join(["?"] * len(columns))
    column_names = ", ".join(columns)
    values = [data[column] for column in columns]

    query = f"""
        INSERT INTO showroom_sales ({column_names})
        VALUES ({placeholders})
    """

    with get_connection() as conn:
        conn.execute(query, values)

    return True


def update_sale(sale_id, data):
    """Update an existing sale record."""
    if not isinstance(data, dict) or not data:
        raise ValueError("Update data cannot be empty.")

    unknown = set(data.keys()) - set(COLUMNS)
    if unknown:
        raise ValueError(f"Invalid columns: {unknown}")

    # Sale ID is the primary key; do not change it.
    data = {
        key: value
        for key, value in data.items()
        if key != "sale_id"
    }

    if not data:
        raise ValueError("No editable fields provided.")

    set_clause = ", ".join(
        [f"{column} = ?" for column in data.keys()]
    )

    values = list(data.values()) + [sale_id]

    query = f"""
        UPDATE showroom_sales
        SET {set_clause}
        WHERE sale_id = ?
    """

    with get_connection() as conn:
        cursor = conn.execute(query, values)

        if cursor.rowcount == 0:
            raise ValueError(f"Sale ID {sale_id} was not found.")

    return True


def delete_sale(sale_id):
    """Delete a sale record."""
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM showroom_sales WHERE sale_id = ?",
            (sale_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError(f"Sale ID {sale_id} was not found.")

    return True


def get_sales_count():
    """Return total number of sales records."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM showroom_sales"
        )
        return cursor.fetchone()[0]
