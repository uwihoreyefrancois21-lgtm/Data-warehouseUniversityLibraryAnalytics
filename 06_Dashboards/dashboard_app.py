"""Interactive Streamlit dashboard for the library warehouse (PostgreSQL).

Run from the project folder with the venv active:
    python -m streamlit run 06_Dashboards\\dashboard_app.py
"""
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db_config import get_engine  # noqa: E402

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SLOT_ORDER = ["Morning", "Afternoon", "Evening"]

st.set_page_config(page_title="Library Analytics", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    engine = get_engine()
    try:
        return pd.read_sql_query("""
            SELECT d.year, d.month, d.day_of_week, f.activity_type, f.quantity, f.loan_days,
                   f.booking_hours, dp.department_name, p.patron_type, r.resource_category,
                   t.slot_name, rm.room_number
            FROM fact_library_usage f
            JOIN dim_date d        ON d.date_key = f.date_key
            JOIN dim_department dp ON dp.department_key = f.department_key
            JOIN dim_patron p      ON p.patron_key = f.patron_key
            JOIN dim_resource r    ON r.resource_key = f.resource_key
            JOIN dim_time_slot t   ON t.time_slot_key = f.time_slot_key
            LEFT JOIN dim_room rm  ON rm.room_key = f.room_key
        """, engine)
    finally:
        engine.dispose()


base = load_data()
base["month_label"] = base["year"].astype(str) + "-" + base["month"].astype(str).str.zfill(2)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
years = sorted(base["year"].unique().tolist())
services = sorted(base["activity_type"].unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)
service_sel = st.sidebar.multiselect("Service", services, default=services)

df = base[base["year"].isin(year_sel) & base["activity_type"].isin(service_sel)]
st.title("University Library Analytics")
if df.empty:
    st.warning("No data for the selected filters.")
    st.stop()

t1, t2, t3 = st.tabs(["Executive", "Department", "Operational"])

# ---------- Executive ----------
with t1:
    loans = int((df["activity_type"] == "Book Loan").sum())
    downloads = int(df.loc[df["activity_type"] == "Digital Download", "quantity"].sum())
    bookings = int((df["activity_type"] == "Room Booking").sum())
    avg_loan = df.loc[df["activity_type"] == "Book Loan", "loan_days"].astype(float).mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Physical loans", f"{loans:,}")
    c2.metric("Digital downloads", f"{downloads:,}")
    c3.metric("Room bookings", f"{bookings:,}")
    c4.metric("Avg loan (days)", f"{avg_loan:.1f}" if pd.notna(avg_loan) else "n/a")

    trend = df.groupby(["month_label", "activity_type"]).size().reset_index(name="events")
    st.plotly_chart(px.line(trend, x="month_label", y="events", color="activity_type",
                            markers=True, title="Monthly activity by service (events)"))

    mix = df.groupby("activity_type").size().reset_index(name="events")
    st.plotly_chart(px.pie(mix, names="activity_type", values="events", hole=0.4,
                           title="Share of library activity (events)"))

# ---------- Department ----------
with t2:
    by_dept = df.groupby(["department_name", "activity_type"], as_index=False)["quantity"].sum()
    st.plotly_chart(px.bar(by_dept, x="department_name", y="quantity", color="activity_type",
                           barmode="stack", title="Usage by academic department"))

    loan_len = (df[df["activity_type"] == "Book Loan"]
                .groupby("department_name", as_index=False)["loan_days"].mean())
    st.plotly_chart(px.bar(loan_len, x="department_name", y="loan_days",
                           title="Average loan length by department (days)"))

    patron = df.groupby("patron_type", as_index=False)["quantity"].sum()
    st.plotly_chart(px.bar(patron, x="patron_type", y="quantity",
                           title="Usage by patron type"))

# ---------- Operational ----------
with t3:
    rooms = df[df["activity_type"] == "Room Booking"]
    heat = (rooms.groupby(["day_of_week", "slot_name"]).size().unstack(fill_value=0)
            .reindex(index=DAY_ORDER, columns=SLOT_ORDER).fillna(0))
    st.plotly_chart(px.imshow(heat, text_auto=True, aspect="auto",
                              labels=dict(x="Time slot", y="Day", color="Bookings"),
                              title="Study room bookings: day x time slot (peak times)"))

    popular = rooms.groupby("room_number").size().reset_index(name="bookings")
    st.plotly_chart(px.bar(popular, x="room_number", y="bookings",
                           title="Study room popularity"))

with st.expander("Show raw warehouse rows (first 200)"):
    st.dataframe(df.head(200))
