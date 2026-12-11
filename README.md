# Ask-Your-Data Agent

Ask questions about your data in plain English. The agent writes the SQL, runs it on a sample database and shows the result as a table and chart.

## Features
- Converts plain-English questions into SQL
- Shows the generated query for transparency
- Displays results as tables and charts
- Runs read-only queries and blocks DELETE, UPDATE and DROP

## Tech Stack
Python, SQL, Streamlit, [LLM API], [Database]

## How to Run
```bash
git clone [repository link]
cd [folder name]
pip install -r requirements.txt
streamlit run app.py
```
Add your API key as an environment variable named `[KEY_NAME]`. Never upload the key to GitHub.

## Example Questions
- What are the total sales by month?
- Who are the top 5 customers by revenue?

## Test Results
Answered [X] of [N] test questions correctly.

## Author
Pavan Shingote
