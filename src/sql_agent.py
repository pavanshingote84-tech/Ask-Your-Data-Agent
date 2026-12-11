
from src.gemini_client import generate_response


def generate_sql(question):
    """
    Convert a user's English question into a SQLite SELECT query.
    """

    prompt = f"""
You are an expert SQLite Data Analyst.

Your task is to convert the user's question into a valid SQLite SELECT query.

Database Table: showroom_sales

Table Columns:
- sale_id
- sale_date
- customer_name
- customer_age
- gender
- customer_city
- car_brand
- car_model
- car_year
- car_category
- fuel_type
- transmission
- color
- ex_showroom_price
- discount
- final_price
- payment_mode
- salesperson
- branch
- sale_status

Rules:
1. Generate only SQLite SELECT queries.
2. Never generate INSERT, UPDATE, DELETE, DROP, ALTER or CREATE.
3. Use only the showroom_sales table.
4. Use only the columns listed above.
5. Do not use Markdown code blocks.
6. Return only the SQL query.
7. Do not explain the query.
8. For total sales, count records with sale_status = 'Completed'.
9. For revenue, calculate SUM(final_price) only for Completed sales.
10. If the question is unclear or unrelated to this database, return INVALID.

User Question:
{question}

SQL Query:
"""

    sql_query = generate_response(prompt)

    return sql_query.strip().replace("```sql", "").replace("```", "").strip()


if __name__ == "__main__":
    question = "Which car brand has the highest sales?"

    result = generate_sql(question)

    print("User Question:", question)
    print("\nGenerated SQL:")
    print(result)
