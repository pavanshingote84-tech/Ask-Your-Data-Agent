import plotly.express as px
import pandas as pd


def create_chart(df):
    """
    Create a chart based on query results.
    """

    if df.empty:
        return None

    # Check if data has numeric columns
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    if len(df.columns) < 2 or not numeric_columns:
        return None

    # Use first column as category and first numeric column as value
    category_column = df.columns[0]
    value_column = numeric_columns[0]

    # Create bar chart
    fig = px.bar(
        df,
        x=category_column,
        y=value_column,
        title=f"{value_column} by {category_column}",
        text=value_column
    )

    fig.update_layout(
        xaxis_title=category_column,
        yaxis_title=value_column,
        template="plotly_white"
    )

    return fig