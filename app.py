
import streamlit as st
import pandas as pd

from src.sql_agent import generate_sql
from src.db_executor import execute_query
from src.charts import create_chart


# PAGE CONFIG
st.set_page_config(
    page_title="CarVista | Showroom Intelligence",
    page_icon="🚗",
    layout="wide"
)


# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #06101f, #0b1930);
    color: #edf5ff;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3, p, label {
    color: #edf5ff !important;
}

.hero {
    background: linear-gradient(110deg, #102b48, #102038);
    border: 1px solid #24547c;
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 22px;
}

.brand {
    color: #36c8ff;
    font-size: 42px;
    font-weight: 900;
}

.subheading {
    color: #a8c8e7;
    font-size: 17px;
}

.eyebrow {
    color: #42d9ee;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: 700;
}

.metric-card {
    background: linear-gradient(145deg, #132b46, #0c1b30);
    border: 1px solid #284b6d;
    border-radius: 16px;
    padding: 20px;
    min-height: 120px;
}

.metric-label {
    color: #9bbbd7;
    font-size: 14px;
}

.metric-value {
    color: #ffffff;
    font-size: 25px;
    font-weight: 800;
    margin-top: 10px;
}

.section-card {
    background: #0e2036;
    border: 1px solid #244361;
    border-radius: 16px;
    padding: 20px;
    margin-top: 15px;
}

.insight {
    background: linear-gradient(100deg, #103e50, #102b43);
    border: 1px solid #1caec7;
    border-radius: 13px;
    padding: 18px;
    color: white;
    margin: 10px 0;
}

div[data-testid="stTextInput"] input {
    background: #142b43;
    color: white;
    border: 1px solid #315a7c;
    border-radius: 12px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #08b9d8, #2879ff);
    color: white;
    border: none;
    border-radius: 11px;
    font-weight: 800;
    min-height: 45px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    color: white;
    border: 1px solid #50e6ff;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #294a68;
    border-radius: 12px;
}

div[data-testid="stSidebar"] {
    background: #091629;
}

hr {
    border-color: #29445e;
}
</style>
""", unsafe_allow_html=True)


# DATABASE METRICS
def get_metric(query, default="N/A"):
    try:
        columns, rows = execute_query(query)
        if rows:
            return rows[0][0]
    except Exception:
        pass
    return default


total_sales = get_metric(
    "SELECT COUNT(*) FROM showroom_sales"
)

top_brand = get_metric("""
    SELECT car_brand
    FROM showroom_sales
    WHERE sale_status = 'Completed'
    GROUP BY car_brand
    ORDER BY COUNT(*) DESC
    LIMIT 1
""")

top_city = get_metric("""
    SELECT customer_city
    FROM showroom_sales
    WHERE sale_status = 'Completed'
    GROUP BY customer_city
    ORDER BY COUNT(*) DESC
    LIMIT 1
""")

top_fuel = get_metric("""
    SELECT fuel_type
    FROM showroom_sales
    WHERE sale_status = 'Completed'
    GROUP BY fuel_type
    ORDER BY COUNT(*) DESC
    LIMIT 1
""")


# SIDEBAR
with st.sidebar:
    st.markdown("# 🚗 CarVista")
    st.caption("SHOWROOM INTELLIGENCE")
    st.divider()

    st.markdown("### 🏠 Dashboard")
    st.markdown("### 📊 Analytics")
    st.markdown("### 💡 Insights")
    st.markdown("### ℹ️ About")

    st.divider()

    st.markdown("### ⚡ Powered by")
    st.markdown("**Gemini AI**")
    st.caption("Python • SQL • Streamlit")

    st.divider()
    st.caption("Drive Smarter with Data")


# HERO
st.markdown("""
<div class="hero">
    <div class="eyebrow">✦ AI-POWERED ANALYTICS</div>
    <div class="brand">CarVista</div>
    <h2>Showroom Intelligence</h2>
    <div class="subheading">
        Ask questions. Discover insights. Make smarter decisions.
    </div>
    <br>
    <div style="color:#42d9ee;font-size:14px;">
        MULTI-BRAND • ALL CAR TYPES • SMART ANALYTICS
    </div>
</div>
""", unsafe_allow_html=True)


# AI QUESTION
st.markdown("### 🤖 Ask Your Data Agent")

with st.form("question_form"):
    question = st.text_input(
        "Ask a question about car sales",
        placeholder="e.g. Which car brand has the highest sales?"
    )

    submitted = st.form_submit_button(
        "✦ Analyze Data",
        use_container_width=True
    )


# KPI CARDS
st.markdown("### 📌 Showroom Overview")

c1, c2, c3, c4 = st.columns(4)

metrics = [
    (c1, "🚗 Total Records", total_sales),
    (c2, "🏆 Top Brand", top_brand),
    (c3, "📍 Top City", top_city),
    (c4, "⛽ Top Fuel Type", top_fuel)
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)


# SALES OVERVIEW
st.markdown("### 📊 Sales Overview")

try:
    chart_columns, chart_rows = execute_query("""
        SELECT car_brand, COUNT(*) AS total_sales
        FROM showroom_sales
        WHERE sale_status = 'Completed'
        GROUP BY car_brand
        ORDER BY total_sales DESC
    """)

    chart_df = pd.DataFrame(chart_rows, columns=chart_columns)

    fig = create_chart(chart_df)

    if fig is not None:
        fig.update_layout(
            paper_bgcolor="#0e2036",
            plot_bgcolor="#0e2036",
            font_color="#edf5ff",
            title_font_color="#42d9ee",
            xaxis=dict(
                gridcolor="#243e58",
                title_font_color="#9bbbd7"
            ),
            yaxis=dict(
                gridcolor="#243e58",
                title_font_color="#9bbbd7"
            )
        )

        st.plotly_chart(fig, use_container_width=True)

except Exception as e:
    st.info(f"Sales chart unavailable: {e}")


# AI ANALYSIS
if submitted:

    if not question.strip():
        st.warning("Please enter your question.")

    else:
        try:
            with st.spinner("CarVista AI is analyzing your data..."):

                sql_query = generate_sql(question)

                if not sql_query or sql_query.strip().upper() == "INVALID":
                    st.warning(
                        "This question cannot be answered using the available data."
                    )

                else:
                    columns, rows = execute_query(sql_query)
                    df = pd.DataFrame(rows, columns=columns)

                    st.divider()
                    st.markdown("### ✨ AI Insights")

                    if df.empty:
                        st.info("No records found.")

                    elif len(df) == 1 and len(df.columns) == 1:
                        st.markdown(f"""
                        <div class="insight">
                            <div style="color:#55e3f5;font-size:13px;">
                                AI RESULT
                            </div>
                            <div style="font-size:30px;font-weight:800;">
                                {df.iloc[0, 0]}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                    else:
                        st.markdown("#### Query Results")
                        st.dataframe(df, use_container_width=True)

                    with st.expander("🔍 View Generated SQL"):
                        st.code(sql_query, language="sql")

                    result_chart = create_chart(df)

                    if result_chart is not None:
                        result_chart.update_layout(
                            paper_bgcolor="#0e2036",
                            plot_bgcolor="#0e2036",
                            font_color="#edf5ff"
                        )

                        st.markdown("#### 📈 Data Visualization")
                        st.plotly_chart(
                            result_chart,
                            use_container_width=True
                        )

                    st.success("Analysis completed successfully!")

        except Exception as e:
            st.error(f"Analysis failed: {e}")


# FOOTER
st.divider()

st.markdown("""
<div style="text-align:center;color:#7898b5;font-size:12px;">
    CARVISTA SHOWROOM INTELLIGENCE
    <br>
    BUILT WITH PYTHON • SQL • GEMINI AI • STREAMLIT
</div>
""", unsafe_allow_html=True)
