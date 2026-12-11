
import re


def validate_sql(query):
    """
    Validate SQL query before execution.
    Allow only SELECT or WITH queries.
    """

    if not query or not query.strip():
        return False, "SQL query is empty."

    # Remove leading and trailing spaces
    query = query.strip()

    # Remove SQL comments
    cleaned_query = re.sub(
        r"/\*.*?\*/|--[^\r\n]*",
        "",
        query,
        flags=re.DOTALL
    ).strip()

    # Allow only SELECT or WITH
    if not re.match(r"^(SELECT|WITH)\b", cleaned_query, re.IGNORECASE):
        return False, "Only SELECT queries are allowed."

    # Block multiple SQL statements
    if ";" in cleaned_query.rstrip(";"):
        return False, "Multiple SQL statements are not allowed."

    # Block dangerous SQL keywords
    forbidden_keywords = [
        "INSERT", "UPDATE", "DELETE",
        "DROP", "ALTER", "CREATE",
        "REPLACE", "ATTACH", "DETACH",
        "PRAGMA", "VACUUM"
    ]

    for keyword in forbidden_keywords:
        pattern = rf"\b{keyword}\b"

        if re.search(pattern, cleaned_query, re.IGNORECASE):
            return False, f"Forbidden SQL keyword detected: {keyword}"

    return True, "SQL query passed basic validation."


if __name__ == "__main__":

    test_queries = [
        "SELECT * FROM showroom_sales",
        "DELETE FROM showroom_sales",
        "UPDATE showroom_sales SET final_price = 0"
    ]

    for query in test_queries:
        is_valid, message = validate_sql(query)

        print("\nQuery:", query)
        print("Valid:", is_valid)
        print("Message:", message)
