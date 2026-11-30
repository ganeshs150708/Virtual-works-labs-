from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "customer_churn.csv"

st.set_page_config(page_title="Customer Churn Dashboard", page_icon="📊", layout="wide")
st.title("Customer Churn Analysis")
st.caption("Explore subscription cancellations, customer behavior, and retention opportunities.")

@st.cache_data
def load_data():
    df = pd.read_csv(DATA)
    df["churn_label"] = df["churn"].map({0: "Retained", 1: "Churned"})
    df["tenure_group"] = pd.cut(
        df["tenure_months"], [0, 6, 12, 24, 48, float("inf")],
        labels=["0-6 months", "7-12 months", "13-24 months", "25-48 months", "49+ months"],
        include_lowest=True
    )
    return df

df = load_data()
st.warning("This project currently uses synthetic demonstration data. Replace the CSV with authorized real data before making business decisions.")

with st.sidebar:
    st.header("Filters")
    contract_options = ["All"] + sorted(df["contract_type"].dropna().unique().tolist())
    contract_choice = st.selectbox("Contract type", contract_options)
    service_options = ["All"] + sorted(df["internet_service"].dropna().unique().tolist())
    service_choice = st.selectbox("Internet service", service_options)

filtered = df.copy()
if contract_choice != "All":
    filtered = filtered[filtered["contract_type"] == contract_choice]
if service_choice != "All":
    filtered = filtered[filtered["internet_service"] == service_choice]

total = len(filtered)
churned = int(filtered["churn"].sum())
rate = filtered["churn"].mean() * 100 if total else 0
avg_tenure = filtered["tenure_months"].mean() if total else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", f"{total:,}")
c2.metric("Churned", f"{churned:,}")
c3.metric("Churn rate", f"{rate:.1f}%")
c4.metric("Average tenure", f"{avg_tenure:.1f} months")

left, right = st.columns(2)
with left:
    st.subheader("Churn by contract")
    contract = filtered.groupby("contract_type")["churn"].mean().mul(100).sort_values(ascending=False)
    st.bar_chart(contract)
with right:
    st.subheader("Churn by tenure group")
    tenure = filtered.groupby("tenure_group", observed=False)["churn"].mean().mul(100)
    st.bar_chart(tenure)

st.subheader("Monthly charges by churn status")
charge_summary = filtered.groupby("churn_label")["monthly_charges"].mean()
st.bar_chart(charge_summary)

st.subheader("Churn rates by customer attributes")
for col in ["payment_method", "tech_support", "internet_service"]:
    if col in filtered.columns:
        table = filtered.groupby(col)["churn"].agg(Customers="count", Churn_Rate="mean").reset_index()
        table["Churn_Rate"] = (table["Churn_Rate"] * 100).round(2)
        st.write(col.replace("_", " ").title())
        st.dataframe(table, use_container_width=True, hide_index=True)

st.subheader("Filtered customer data")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button(
    "Download filtered data as CSV",
    filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_customer_churn.csv",
    mime="text/csv"
)

st.subheader("Retention ideas to investigate")
st.markdown("""
- Understand why customers in high-churn contract groups leave.
- Improve onboarding and support during early tenure.
- Make contract choices and billing details easier to understand.
- Test retention offers and compare results against a control group.
""")
