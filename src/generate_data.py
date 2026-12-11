
import sqlite3
import random
from pathlib import Path
from datetime import date, timedelta

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "car_showroom.db"

# Sample showroom data
CAR_MODELS = {
    "Maruti Suzuki": ["Swift", "Baleno", "Brezza", "Dzire"],
    "Hyundai": ["Creta", "i20", "Venue", "Verna"],
    "Tata": ["Nexon", "Punch", "Harrier", "Tiago"],
    "Mahindra": ["Scorpio", "XUV700", "Thar", "Bolero"],
    "Toyota": ["Innova", "Fortuner", "Glanza", "Hyryder"],
    "Honda": ["City", "Amaze", "Elevate"],
}

CITIES = [
    "Pune", "Mumbai", "Nashik", "Nagpur",
    "Delhi", "Bangalore", "Hyderabad",
    "Chennai", "Jaipur", "Ahmedabad"
]

NAMES = [
    "Aarav Sharma", "Rohan Patil", "Priya Deshmukh",
    "Sneha Joshi", "Amit Kulkarni", "Neha Shah",
    "Rahul Verma", "Pooja Mehta", "Karan Singh",
    "Anjali Pawar", "Siddharth More", "Kavita Jadhav"
]

SALESPERSONS = [
    "Amit", "Rahul", "Priya", "Sneha",
    "Rohit", "Neha", "Karan", "Pooja"
]

BRANCHES = [
    "Pune Main Branch", "Mumbai Branch",
    "Nashik Branch", "Nagpur Branch",
    "Delhi Branch", "Bangalore Branch"
]


def generate_dummy_data(total_records=1500):
    random.seed(42)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    records = []

    start_date = date(2024, 1, 1)
    end_date = date(2026, 12, 1)
    total_days = (end_date - start_date).days

    for sale_id in range(1, total_records + 1):

        sale_date = start_date + timedelta(
            days=random.randint(0, total_days)
        )

        customer_name = random.choice(NAMES)
        customer_age = random.randint(21, 65)
        gender = random.choice(["Male", "Female"])

        customer_city = random.choice(CITIES)

        car_brand = random.choice(list(CAR_MODELS.keys()))
        car_model = random.choice(CAR_MODELS[car_brand])

        car_year = random.randint(2021, 2026)

        car_category = random.choice([
            "SUV", "Sedan", "Hatchback"
        ])

        fuel_type = random.choice([
            "Petrol", "Diesel", "Electric", "CNG"
        ])

        transmission = random.choice([
            "Manual", "Automatic"
        ])

        color = random.choice([
            "White", "Black", "Red", "Blue",
            "Silver", "Grey"
        ])

        ex_showroom_price = random.randint(
            500000, 2500000
        )

        discount = random.randint(5000, 100000)

        final_price = ex_showroom_price - discount

        payment_mode = random.choice([
            "Cash", "Loan", "UPI", "Credit Card"
        ])

        salesperson = random.choice(SALESPERSONS)
        branch = random.choice(BRANCHES)

        sale_status = random.choices(
            ["Completed", "Pending", "Cancelled"],
            weights=[80, 12, 8],
            k=1
        )[0]

        records.append((
            sale_id,
            sale_date.isoformat(),
            customer_name,
            customer_age,
            gender,
            customer_city,
            car_brand,
            car_model,
            car_year,
            car_category,
            fuel_type,
            transmission,
            color,
            ex_showroom_price,
            discount,
            final_price,
            payment_mode,
            salesperson,
            branch,
            sale_status
        ))

    cursor.executemany("""
        INSERT OR REPLACE INTO showroom_sales (
            sale_id, sale_date, customer_name, customer_age,
            gender, customer_city, car_brand, car_model,
            car_year, car_category, fuel_type, transmission,
            color, ex_showroom_price, discount, final_price,
            payment_mode, salesperson, branch, sale_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    connection.commit()

    cursor.execute("SELECT COUNT(*) FROM showroom_sales")
    count = cursor.fetchone()[0]

    connection.close()

    print(f"Successfully generated {total_records} dummy records!")
    print(f"Total records in database: {count}")


if __name__ == "__main__":
    generate_dummy_data()
