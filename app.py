import streamlit as st
import pandas as pd
import plotly.express as px
import base64
import sqlite3
from src.db_setup import DB_PATH
from pathlib import Path

from src.sql_agent import generate_sql
from src.db_executor import execute_query
from src.data_manager import get_all_sales, get_sales_count
from src.data_manager import COLUMNS

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CarVista | Showroom Intelligence",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- THEME ----------------
BG = "#07111F"
CARD = "#101F32"
CYAN = "#22D3EE"
BLUE = "#168BFF"
WHITE = "#F2F7FC"
MUTED = "#91A8C0"

st.markdown("""
<style>
.stApp { background: #07111F; color: #F2F7FC; }
header[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1800px;
    padding-top: .5rem;
    padding-bottom: .5rem;
    padding-left: 1.2rem;
    padding-right: 1.2rem;
}

section[data-testid="stSidebar"] {
    background: #071321;
    border-right: 1px solid #203A55;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    height: 100vh !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    padding-top: 0.5rem !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-top: .25rem !important;
    padding-bottom: .2rem !important;
}

section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: .15rem !important;
}

section[data-testid="stSidebar"] * {
    color: #EAF4FF;
}

section[data-testid="stSidebar"] .stButton button {
    min-height: 2rem;
    padding: .25rem .6rem;
    text-align: left;
    border-radius: 8px;
    background: #102238;
    border: 1px solid #203A55;
    color: #EAF4FF;
    font-size: 13px;
}

section[data-testid="stSidebar"] hr {
    margin-top: 4px !important;
    margin-bottom: 4px !important;
}

h1, h2, h3, h4, p, label {
    color: #F2F7FC;
}

h1 {font-size: 27px !important;}
h2 {font-size: 20px !important;}
h3 {font-size: 16px !important;}

div[data-testid="stVerticalBlock"] {
    gap: .55rem;
}

  .hero {
    border: 1px solid #234968;
    border-radius: 16px;
    padding: 12px 25px;
    min-height: 115px;
    background: #0B1B2D !important;
    background-image: none !important;
    margin-top: 12px;
    margin-bottom: 5px;
}


.hero-tag {
    color: #22D3EE;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-title {
    color: white;
    font-size: 32px;
    font-weight: 900;
}

.hero-sub {
    color: #D1E2F2;
    font-size: 12px;
}

.metric-card {
    background: linear-gradient(145deg,#142A43,#0D1B2D);
    border: 1px solid #254561;
    border-radius: 13px;
    padding: 12px;
    min-height: 85px;
}

.metric-label {
    color: #9CB4CC;
    font-size: 11px;
}

.metric-value {
    color: white;
    font-size: 23px;
    font-weight: 850;
}

.metric-note {
    color: #22D3EE;
    font-size: 10px;
}

.panel {
    background: #101F32;
    border: 1px solid #203A55;
    border-radius: 13px;
    padding: 10px;
}

.panel-title {
    color: white;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 5px;
}

.insight {
    background: #142B40;
    border: 1px solid #23506B;
    border-radius: 8px;
    padding: 8px;
    margin-bottom: 5px;
    color: #DDEEFF;
    font-size: 11px;
}

div[data-testid="stTextInput"] input {
    background: #132A40;
    color: white;
    border: 1px solid #315574;
}

.stButton button, .stFormSubmitButton button {
    background: linear-gradient(90deg,#089FC5,#286AF0);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 800;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #203A55;
    border-radius: 8px;
}

.status-card {
    background: #10283A;
    border: 1px solid #24506A;
    border-radius: 10px;
    padding: 12px 14px;
    color: #EAF4FF;
    margin-bottom: 8px;
    font-size: 14px;
}

.status-ok {
    color: #4ADE80;
    font-weight: 700;
}

.status-note {
    color: #67D8F0;
    font-weight: 700;
}

footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE FUNCTIONS ----------------
def get_df(query):
    columns, rows = execute_query(query)
    return pd.DataFrame(rows, columns=columns)


def money(value):
    try:
        return "₹{:,.0f}".format(float(value or 0))
    except (ValueError, TypeError):
        return "₹0"


def run_ai_question(question):
    if not question.strip():
        st.warning("Please enter a question.")
        return

    try:
        with st.spinner("CarVista AI is analyzing your data..."):
            sql = generate_sql(question)

            if not sql or sql.strip().upper() == "INVALID":
                st.warning(
                    "This question cannot be answered using available data."
                )
                return

            columns, rows = execute_query(sql)
            result = pd.DataFrame(rows, columns=columns)

            st.markdown("### ✨ AI Analysis Result")

            if result.empty:
                st.info("No records found.")
            else:
                st.dataframe(result, width="stretch", height=250)

            with st.expander("View Generated SQL"):
                st.code(sql, language="sql")

            st.success("Analysis completed successfully!")

    except Exception as e:
        st.error(f"Analysis failed: {e}")


# ---------------- LOAD DATABASE ----------------
try:
    overview = get_df("""
        SELECT
            COUNT(*) AS total_sales,
            COALESCE(SUM(final_price),0) AS revenue,
            COALESCE(AVG(final_price),0) AS average_price
        FROM showroom_sales
        WHERE sale_status = 'Completed'
    """)

    metrics = overview.iloc[0]
    total_sales = int(metrics["total_sales"])
    revenue = metrics["revenue"]
    average_price = metrics["average_price"]

    brand_df = get_df("""
        SELECT car_brand, COUNT(*) AS total_sales
        FROM showroom_sales
        WHERE sale_status = 'Completed'
        GROUP BY car_brand
        ORDER BY total_sales DESC
    """)

    monthly_df = get_df("""
        SELECT strftime('%Y-%m', sale_date) AS month,
               COUNT(*) AS total_sales
        FROM showroom_sales
        WHERE sale_status = 'Completed'
        GROUP BY month
        ORDER BY month
    """)

    recent_df = get_df("""
        SELECT sale_date, car_brand, car_model,
               customer_city, final_price
        FROM showroom_sales
        WHERE sale_status = 'Completed'
        ORDER BY sale_date DESC
        LIMIT 5
    """)

    top_brand = (
        str(brand_df.iloc[0]["car_brand"])
        if not brand_df.empty else "N/A"
    )

except Exception as e:
    st.error(f"Database connection error: {e}")
    st.stop()


# ---------------- SIDEBAR NAVIGATION ----------------
pages = [
    "🏠 Dashboard",
    "📊 Sales Analytics",
    "🚘 Vehicle Sales",
    "👥 Customers",
    "🗂️ Data Management",
    "✨ AI Assistant",
    "📄 Reports",
    "⚙️ Settings"
]


if "carvista_navigation" not in st.session_state:
    st.session_state.carvista_navigation = "🏠 Dashboard"

with st.sidebar:
   # st.image("assets/fortuner.png", width=170)

    st.markdown(
        "<h2 style='color:#22D3EE;margin-bottom:0;'>🚗 CarVista</h2>",
        unsafe_allow_html=True
    )
    st.caption("SHOWROOM INTELLIGENCE")
    st.divider()
    st.caption("NAVIGATION")

    for page in pages:
        if st.button(
            page,
            key=f"nav_{page}",
            type=(
                "primary"
                if st.session_state.carvista_navigation == page
                else "secondary"
            ),
            width="stretch"
        ):
            st.session_state.carvista_navigation = page

    st.divider()
    st.markdown("**SYSTEM STATUS**")
    st.caption("🟢 Database Connected")
    st.caption("🟢 Gemini AI Available")
    st.divider()
    st.caption("POWERED BY")
    st.caption("Python • SQL • Gemini AI")
    st.caption("CarVista v1.0")

selected_page = st.session_state.carvista_navigation


# ---------------- HERO IMAGE ----------------

hero_style = "background: #0B1B2D;"

# ---------------- TOP HEADER ----------------
header_left, header_right = st.columns([5, 1])

with header_left:
    st.markdown(
        "<div style='color:#91A8C0;font-size:12px;'>"
        "CARVISTA / SHOWROOM INTELLIGENCE"
        "</div>",
        unsafe_allow_html=True
    )

with header_right:
    st.markdown(
        "<div style='text-align:right;color:#22D3EE;"
        "font-size:12px;'>● SYSTEM ONLINE</div>",
        unsafe_allow_html=True
    )


# ==================================================
# DASHBOARD PAGE
# ==================================================
if selected_page == "🏠 Dashboard":

    st.markdown(
        f"""
        <div class="hero" style="{hero_style}">
            <div class="hero-tag">✦ AI-POWERED SHOWROOM ANALYTICS</div>
            <div class="hero-title">CarVista</div>
            <div style="font-size:17px;font-weight:700;color:white;">
                Turn Your Data into Driving Decisions
            </div>
            <div class="hero-sub">
                Discover insights. Analyze performance.
                Make smarter business decisions.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### 📊 Showroom Overview")

    c1, c2, c3 = st.columns(3)

    kpis = [
        (c1, "🚗 TOTAL SALES", f"{total_sales:,}", "Completed transactions"),
        (c2, "💰 TOTAL REVENUE", money(revenue), "Completed sales value"),
        (c3, "📈 AVERAGE PRICE", money(average_price), "Average selling price")
    ]

    for col, label, value, note in kpis:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-note">✦ {note}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("### 📈 Sales Analytics")

    chart1, chart2 = st.columns([1.4, 1])

    with chart1:
        st.markdown(
            '<div class="panel-title">📊 Sales Overview</div>',
            unsafe_allow_html=True
        )

        if not monthly_df.empty:
            fig = px.line(
                monthly_df,
                x="month",
                y="total_sales",
                markers=True
            )

            fig.update_traces(
                line=dict(color="#22B8F0", width=3),
                marker=dict(size=7)
            )

            fig.update_layout(
                paper_bgcolor="#101F32",
                plot_bgcolor="#101F32",
                font_color="#DDEEFF",
                margin=dict(l=5, r=5, t=5, b=5),
                height=190,
                xaxis_title=None,
                yaxis_title=None,
                showlegend=False,
                xaxis=dict(
                    gridcolor="#203A55",
                    tickfont=dict(color="#F2F7FC")
                ),
                yaxis=dict(
                    gridcolor="#203A55",
                    tickfont=dict(color="#F2F7FC")
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={"displayModeBar": False}
            )
        else:
            st.info("No monthly sales data.")

    with chart2:
        st.markdown(
            '<div class="panel-title">🥧 Brand Distribution</div>',
            unsafe_allow_html=True
        )

        if not brand_df.empty:
            fig = px.pie(
                brand_df,
                names="car_brand",
                values="total_sales",
                hole=0.62
            )

            fig.update_layout(
                paper_bgcolor="#101F32",
                plot_bgcolor="#101F32",
                font_color="#DDEEFF",
                margin=dict(l=5, r=5, t=5, b=5),
                height=190,
                legend=dict(
                    orientation="h",
                    y=-0.12,
                    font=dict(size=9)
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={"displayModeBar": False}
            )
        else:
            st.info("No brand data.")

    st.markdown("### ✨ Insights & AI Assistant")

    left, middle, right = st.columns([1, 1.4, 1])

    with left:
        st.markdown("**💡 Quick Insights**")

        st.markdown(
            f'<div class="insight">🏆 Top Brand: <b>{top_brand}</b></div>',
            unsafe_allow_html=True
        )

        if not brand_df.empty:
            st.markdown(
                f'<div class="insight">🚗 Brand Sales: '
                f'<b>{int(brand_df.iloc[0]["total_sales"]):,}</b></div>',
                unsafe_allow_html=True
            )

        st.markdown(
            f'<div class="insight">💰 Average Price: '
            f'<b>{money(average_price)}</b></div>',
            unsafe_allow_html=True
        )

    with middle:
        st.markdown("**✨ Ask Your Data Agent**")

        with st.form("dashboard_ai_form"):
            question = st.text_input(
                "Ask your data",
                placeholder="e.g. Which brand has highest sales?",
                label_visibility="collapsed"
            )

            submitted = st.form_submit_button(
                "✦ Analyze Data",
                width="stretch"
            )

        if submitted:
            run_ai_question(question)

    with right:
        st.markdown("**🕒 Recent Activity**")

        if not recent_df.empty:
            for _, row in recent_df.head(3).iterrows():
                st.markdown(
                    f'<div class="insight">🚘 {row["car_brand"]} '
                    f'{row["car_model"]}<br>'
                    f'<span style="color:#91A8C0;">'
                    f'{row["customer_city"]} · '
                    f'{money(row["final_price"])}</span></div>',
                    unsafe_allow_html=True
                )
        else:
            st.caption("No recent activity.")


elif selected_page == "🗂️ Data Management":

    st.markdown("## 🗂️ Data Management")
    st.caption("Manage your showroom sales data from the frontend.")

    total_records = get_sales_count()

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Records", f"{total_records:,}")

    with col2:
        st.metric("Database", "Connected")

    st.divider()


    st.markdown("### ➕ Add New Sale")

    with st.expander("Open New Sale Form", expanded=False):

        with st.form("add_sale_form"):

            c1, c2 = st.columns(2)

            with c1:
                sale_id = st.number_input(
                    "Sale ID",
                    min_value=1,
                    step=1
                )

                sale_date = st.date_input("Sale Date")
                customer_name = st.text_input("Customer Name")
                customer_age = st.number_input(
                    "Customer Age", min_value=18, max_value=100, value=25
                )
                gender = st.selectbox("Gender", ["Male", "Female", "Other"])
                customer_city = st.text_input("Customer City")
                car_brand = st.text_input("Car Brand")
                car_model = st.text_input("Car Model")
                car_year = st.number_input(
                    "Car Year", min_value=1990, max_value=2035, value=2026
                )

            with c2:
                car_category = st.selectbox(
                    "Car Category",
                    ["Hatchback", "Sedan", "SUV", "MUV", "Luxury", "Other"]
                )
                fuel_type = st.selectbox(
                    "Fuel Type", ["Petrol", "Diesel", "CNG", "Electric", "Hybrid"]
                )
                transmission = st.selectbox(
                    "Transmission", ["Manual", "Automatic"]
                )
                color = st.text_input("Color")
                ex_showroom_price = st.number_input(
                    "Ex-Showroom Price", min_value=0.0, step=10000.0
                )
                discount = st.number_input(
                    "Discount", min_value=0.0, step=1000.0
                )
                final_price = st.number_input(
                    "Final Price", min_value=0.0, step=10000.0
                )
                payment_mode = st.selectbox(
                    "Payment Mode", ["Cash", "Loan", "Online", "Card", "Other"]
                )
                salesperson = st.text_input("Salesperson")
                branch = st.text_input("Branch")
                sale_status = st.selectbox(
                    "Sale Status", ["Completed", "Pending", "Cancelled"]
                )

            submitted = st.form_submit_button(
                "💾 Save New Sale",
                width="stretch"
            )

            if submitted:
                from src.data_manager import add_sale

                new_sale = {
                    "sale_id": int(sale_id),
                    "sale_date": str(sale_date),
                    "customer_name": customer_name.strip(),
                    "customer_age": int(customer_age),
                    "gender": gender,
                    "customer_city": customer_city.strip(),
                    "car_brand": car_brand.strip(),
                    "car_model": car_model.strip(),
                    "car_year": int(car_year),
                    "car_category": car_category,
                    "fuel_type": fuel_type,
                    "transmission": transmission,
                    "color": color.strip(),
                    "ex_showroom_price": ex_showroom_price,
                    "discount": discount,
                    "final_price": final_price,
                    "payment_mode": payment_mode,
                    "salesperson": salesperson.strip(),
                    "branch": branch.strip(),
                    "sale_status": sale_status
                }

                try:
                    if not customer_name.strip() or not car_brand.strip():
                        raise ValueError("Customer Name and Car Brand are required.")

                    if discount > ex_showroom_price:
                        raise ValueError("Discount cannot exceed Ex-Showroom Price.")

                    if final_price > ex_showroom_price - discount:
                        raise ValueError("Final Price cannot exceed price after discount.")

                    add_sale(new_sale)
                    st.success("New sale saved successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Unable to save sale: {e}")


    st.markdown("### 📥 Import Excel / CSV")

    uploaded_file = st.file_uploader(
        "Upload Showroom Sales File",
        type=["xlsx", "csv"],
        key="sales_import_file"
    )

    if uploaded_file is not None:
        import pandas as pd

        try:
            if uploaded_file.name.endswith(".csv"):
                import_df = pd.read_csv(uploaded_file)
            else:
                import_df = pd.read_excel(uploaded_file)

            st.write("File Preview")
            st.dataframe(import_df.head(5), width="stretch")

            st.caption(f"Rows: {len(import_df):,}")

            if st.button("📥 Import Data", key="import_sales_button"):
                from src.data_manager import add_sale, COLUMNS

                missing_columns = set(COLUMNS) - set(import_df.columns)
                extra_columns = set(import_df.columns) - set(COLUMNS)

                if missing_columns or extra_columns:
                    st.error(
                        f"Column mismatch. Missing: {sorted(missing_columns)} "
                        f"| Extra: {sorted(extra_columns)}"
                    )
                else:
                    try:
                        records = import_df[COLUMNS].to_dict("records")

                        with st.spinner("Importing records..."):
                            with sqlite3.connect(DB_PATH) as conn:
                                conn.execute("BEGIN")
                                conn.executemany(
                                    """
                                    INSERT INTO showroom_sales (
                                        sale_id, sale_date, customer_name,
                                        customer_age, gender, customer_city,
                                        car_brand, car_model, car_year,
                                        car_category, fuel_type, transmission,
                                        color, ex_showroom_price, discount,
                                        final_price, payment_mode, salesperson,
                                        branch, sale_status
                                    ) VALUES (
                                        :sale_id, :sale_date, :customer_name,
                                        :customer_age, :gender, :customer_city,
                                        :car_brand, :car_model, :car_year,
                                        :car_category, :fuel_type, :transmission,
                                        :color, :ex_showroom_price, :discount,
                                        :final_price, :payment_mode, :salesperson,
                                        :branch, :sale_status
                                    )
                                    """,
                                    records
                                )

                        st.success(f"Imported {len(records)} records successfully!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Import failed: {e}")

        except Exception as e:
            st.error(f"Unable to read file: {e}")



    st.markdown("### 📋 Existing Sales Records")


    st.markdown("### 📤 Export Data")

    export_data = get_all_sales()

    if export_data:
        export_df = pd.DataFrame(export_data)

        col1, col2 = st.columns(2)

        with col1:
            csv_data = export_df.to_csv(index=False).encode("utf-8-sig")

            st.download_button(
                "📥 Download CSV",
                data=csv_data,
                file_name="carvista_sales.csv",
                mime="text/csv",
                width="stretch"
            )

        with col2:
            import io

            excel_buffer = io.BytesIO()

            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                export_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Sales Data"
                )

            st.download_button(
                "📊 Download Excel",
                data=excel_buffer.getvalue(),
                file_name="carvista_sales.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch"
            )
    else:
        st.info("No records available to export.")


    sales_data = get_all_sales()

    if sales_data:
        import pandas as pd

        df = pd.DataFrame(sales_data)

        search = st.text_input(
            "🔍 Search Records",
            placeholder="Search customer, brand, model or city..."
        )

        if search:
            mask = df.astype(str).apply(
                lambda column: column.str.contains(
                    search, case=False, na=False
                )
            ).any(axis=1)
            df = df[mask]

        st.markdown("### ✏️ Edit Existing Sale")

        sale_ids = df["sale_id"].tolist()

        if sale_ids:
            selected_sale_id = st.selectbox(
                "Select Sale ID to Edit",
                sale_ids,
                key="edit_sale_id"
            )

            selected_record = next(
                (row for row in sales_data
                 if row["sale_id"] == selected_sale_id),
                None
            )

            if selected_record:
                with st.expander("Edit Selected Record", expanded=False):

                    with st.form("edit_sale_form"):

                        edit_data = {}

                        for column in COLUMNS:
                            if column == "sale_id":
                                st.text_input(
                                    "Sale ID",
                                    value=str(selected_record[column]),
                                    disabled=True
                                )
                            else:
                                edit_data[column] = st.text_input(
                                    column.replace("_", " ").title(),
                                    value=str(selected_record[column] or ""),
                                    key=f"edit_{column}"
                                )

                        update_clicked = st.form_submit_button(
                            "💾 Update Sale",
                            width="stretch"
                        )

                        if update_clicked:
                            from src.data_manager import update_sale

                            try:
                                update_sale(selected_sale_id, edit_data)
                                st.success("Sale updated successfully!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Update failed: {e}")


        st.caption(f"Showing {len(df):,} records")


        st.markdown("### 🗑️ Delete Existing Sale")

        delete_sale_id = st.selectbox(
            "Select Sale ID to Delete",
            df["sale_id"].tolist(),
            key="delete_sale_id"
        )

        confirm_delete = st.checkbox(
            f"I confirm that I want to delete Sale ID {delete_sale_id}",
            key="confirm_delete"
        )

        if st.button(
            "🗑️ Delete Selected Sale",
            disabled=not confirm_delete,
            type="primary"
        ):
            from src.data_manager import delete_sale

            try:
                delete_sale(int(delete_sale_id))
                st.success(f"Sale ID {delete_sale_id} deleted successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Delete failed: {e}")


        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No sales records found in the database.")


            


# ==================================================
# SALES ANALYTICS PAGE
# ==================================================
elif selected_page == "📊 Sales Analytics":

    st.title("📊 Sales Analytics")
    st.caption("Explore showroom sales performance.")

    a, b = st.columns(2)

    with a:
        st.metric("Total Completed Sales", f"{total_sales:,}")

    with b:
        st.metric("Total Revenue", money(revenue))

    if not monthly_df.empty:
        fig = px.bar(
            monthly_df,
            x="month",
            y="total_sales",
            color="total_sales",
            title="Monthly Sales Performance",
            color_continuous_scale=["#155E9B", "#22D3EE"]
        )

        fig.update_layout(
            paper_bgcolor=CARD,
            plot_bgcolor=CARD,
            font_color=WHITE,
            xaxis=dict(
                gridcolor="#29445F",
                tickfont=dict(color=WHITE)
            ),
            yaxis=dict(
                gridcolor="#29445F",
                tickfont=dict(color=WHITE)
            )
        )

        st.plotly_chart(fig, width="stretch")

    if not brand_df.empty:
        fig = px.bar(
            brand_df,
            x="car_brand",
            y="total_sales",
            color="car_brand",
            title="Brand-wise Sales"
        )

        fig.update_layout(
            paper_bgcolor=CARD,
            plot_bgcolor=CARD,
            font_color=WHITE,
            showlegend=False,
            xaxis=dict(
                gridcolor="#29445F",
                tickfont=dict(color=WHITE)
            ),
            yaxis=dict(
                gridcolor="#29445F",
                tickfont=dict(color=WHITE)
            )
        )

        st.plotly_chart(fig, width="stretch")

    st.subheader("Brand Sales Details")
    st.dataframe(brand_df, width="stretch", height=300)


# ==================================================
# VEHICLE SALES PAGE
# ==================================================
elif selected_page == "🚘 Vehicle Sales":

    st.title("🚘 Vehicle Sales Analysis")

    st.caption(
        "Analyze completed sales by brand, model, category and fuel type. "
        "This is sales history, not live stock availability."
    )

    inventory = get_df("""
        SELECT car_brand, car_model, car_category,
               fuel_type, transmission,
               COUNT(*) AS completed_sales
        FROM showroom_sales
        WHERE sale_status = 'Completed'
        GROUP BY car_brand, car_model, car_category,
                 fuel_type, transmission
        ORDER BY completed_sales DESC
    """)

    st.metric(
        "Brand-Model Combinations in Completed Sales",
        len(inventory)
    )

    brand_filter = st.selectbox(
        "Select Brand",
        ["All Brands"] + sorted(
            inventory["car_brand"].dropna().unique().tolist()
        )
    )

    filtered = inventory.copy()

    if brand_filter != "All Brands":
        filtered = filtered[
            filtered["car_brand"] == brand_filter
        ]

    st.dataframe(
        filtered,
        width="stretch",
        height=500
    )

    st.download_button(
        "⬇️ Download Vehicle Sales CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        "carvista_vehicle_sales.csv",
        "text/csv"
    )


# ==================================================
# CUSTOMERS PAGE
# ==================================================
elif selected_page == "👥 Customers":

    st.title("👥 Customer Analysis")

    customer_summary = get_df("""
        SELECT customer_city,
               COUNT(*) AS total_purchases,
               COUNT(DISTINCT customer_name) AS unique_customers,
               ROUND(AVG(customer_age),1) AS average_age
        FROM showroom_sales
        GROUP BY customer_city
        ORDER BY total_purchases DESC
    """)

    st.subheader("City-wise Customer Summary")

    st.dataframe(
        customer_summary,
        width="stretch",
        height=300
    )

    customers = get_df("""
        SELECT customer_name, customer_age, gender,
               customer_city, car_brand, car_model,
               sale_date, final_price
        FROM showroom_sales
        ORDER BY sale_date DESC
        LIMIT 100
    """)

    st.subheader("Recent Customer Records")
    st.caption("Showing latest 100 purchase records.")

    st.dataframe(
        customers,
        width="stretch",
        height=400
    )


# ==================================================
# AI ASSISTANT PAGE
# ==================================================
elif selected_page == "✨ AI Assistant":

    st.title("✨ CarVista AI Assistant")
    st.caption("Ask questions about your showroom database.")

    st.markdown(
        '<div class="panel">Ask questions in natural language. '
        'CarVista AI will generate SQL and retrieve database results.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("full_ai_form"):
        ai_question = st.text_input(
            "Your Question",
            placeholder="e.g. Show top 10 car models by sales"
        )

        ai_submit = st.form_submit_button(
            "✦ Ask CarVista AI",
            width="stretch"
        )

    if ai_submit:
        run_ai_question(ai_question)

    st.markdown("### Try these questions")

    st.write("- Which car brand has the highest sales?")
    st.write("- What is the total revenue generated?")
    st.write("- Show top 10 car models by sales.")
    st.write("- Which city has the highest number of customers?")
    st.write("- Show monthly sales performance.")


# ==================================================
# REPORTS PAGE
# ==================================================
elif selected_page == "📄 Reports":

    st.title("📄 Showroom Reports")
    st.caption("Explore the complete showroom sales dataset.")

    all_records = get_df("""
        SELECT *
        FROM showroom_sales
        ORDER BY sale_date DESC
    """)

    st.metric(
        "Total Database Records",
        f"{len(all_records):,}"
    )

    search_text = st.text_input(
        "Search records",
        placeholder="Search brand, model, city or customer..."
    )

    report_df = all_records.copy()

    if search_text.strip():
        mask = report_df.astype(str).apply(
            lambda column: column.str.contains(
                search_text,
                case=False,
                na=False
            )
        ).any(axis=1)

        report_df = report_df[mask]

    st.caption(
        f"Showing {len(report_df):,} matching records."
    )

    st.dataframe(
        report_df,
        width="stretch",
        height=480
    )

    st.download_button(
        "⬇️ Download Complete Report CSV",
        report_df.to_csv(index=False).encode("utf-8"),
        "carvista_sales_report.csv",
        "text/csv"
    )


# ==================================================
# SETTINGS PAGE
# ==================================================
elif selected_page == "⚙️ Settings":

    st.title("⚙️ Application Settings")
    st.subheader("System Information")

    st.markdown(
        '<div class="status-card">'
        '<span class="status-ok">● CONNECTED</span> &nbsp; Database'
        '</div>'
        '<div class="status-card">'
        '<span class="status-ok">● AVAILABLE</span> &nbsp; SQL Query Engine'
        '</div>'
        '<div class="status-card">'
        '<span class="status-note">● ON DEMAND</span> &nbsp; '
        'Gemini AI (used when you submit a question)'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("**Application:** CarVista Showroom Intelligence")
    st.write("**Database:** SQLite")
    st.write("**Main Table:** showroom_sales")

    st.write(
        "**Total Records:**",
        f"{len(get_df('SELECT sale_id FROM showroom_sales')):,}"
    )

    st.write("**AI Engine:** Gemini")
    st.write("**Frontend:** Streamlit")

    st.caption(
        "CarVista v1.0 | Built with Python, SQL, Gemini AI and Streamlit"
    )


# ---------------- FOOTER ----------------
st.markdown("---")

st.markdown(
    "<div style='text-align:center;color:#7898B5;font-size:10px;'>"
    "CARVISTA SHOWROOM INTELLIGENCE · PYTHON · SQL · GEMINI AI"
    "</div>",
    unsafe_allow_html=True
)