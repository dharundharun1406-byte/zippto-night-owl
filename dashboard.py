
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="ZIPTTO NIGHT OWL",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Night Delivery Business Intelligence Dashboard")

@st.cache_data
def load_data():
    df = pd.read_csv("orders.csv")
    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce"
    )
    df = df.drop_duplicates(
        subset=["order_id", "status"], keep="first"
    )
    df["city"] = df["city"].replace({
        "Bangalore": "Bengaluru",
        "blr": "Bengaluru",
        "Bombay": "Mumbai",
        "Gurgaon": "Gurugram",
        "Hyd": "Hyderabad"
    })
    df = df[df["is_test"] == False]
    df = df[df["status"].isin(["DELIVERED", "REFUNDED"])]
    df = df[df["created_at"].notna()]
    return df

df = load_data()

# Convert timestamps to IST where needed
df["hour"] = df["created_at"].dt.hour
df["night"] = df["hour"].between(0, 3)
df["period"] = df["night"].map({
    True: "Night",
    False: "Day"
})

st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(df["city"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

periods = ["All", "Day", "Night"]
selected_period = st.sidebar.selectbox("Select Period", periods)

filtered = df.copy()

if selected_city != "All":
    filtered = filtered[filtered["city"] == selected_city]

if selected_period != "All":
    filtered = filtered[filtered["period"] == selected_period]

delivered = filtered[filtered["status"] == "DELIVERED"]

total_orders = len(delivered)
night_orders = len(delivered[delivered["night"]])
gmv = delivered["gmv"].sum()
aov = delivered["gmv"].mean() if total_orders else 0
on_time = (
    (delivered["delivered_minutes"] <= delivered["promised_minutes"]).mean() * 100
    if total_orders else 0
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Night Orders", f"{night_orders:,}")
c3.metric("Delivered GMV", f"₹{gmv:,.0f}")
c4.metric("Average Order Value", f"₹{aov:,.2f}")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Orders by City")
    city_data = delivered.groupby("city").size().sort_values(ascending=False)
    st.bar_chart(city_data)

with right:
    st.subheader("Day vs Night Orders")
    period_data = delivered.groupby("period").size()
    st.bar_chart(period_data)

st.divider()

st.subheader("Delivery Performance")
p1, p2 = st.columns(2)
p1.metric("On-Time Delivery Rate", f"{on_time:.2f}%")

refunds = filtered[filtered["status"] == "REFUNDED"]
refund_rate = (
    len(refunds) / (len(delivered) + len(refunds)) * 100
    if len(delivered) + len(refunds) else 0
)
p2.metric("Refund Rate", f"{refund_rate:.2f}%")

st.subheader("Daily Order Trend")
daily = delivered.groupby(delivered["created_at"].dt.date).size()
st.line_chart(daily)

st.subheader("Dataset Preview")
st.dataframe(filtered.head(100), use_container_width=True)

st.caption("ZIPTTO NIGHT OWL | AI Data Analytics Project | Elite Engineer")
