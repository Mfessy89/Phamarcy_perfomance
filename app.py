import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Saanjh Pharmacy Performance", page_icon="💊", layout="wide")
DATA = Path(__file__).parent / "data" / "pharmacy_sales_clean.csv"
df = pd.read_csv(DATA, parse_dates=["month"])
st.title("💊 Saanjh Pharmacy Performance Dashboard")
st.caption("September 2025 – October 2026 | Fictional EdVyro training dataset | Currency: INR")
st.info("Operational sales and inventory analysis only. No medical, efficacy, or patient-outcome claims are made.")

# Sidebar filters
st.sidebar.header("Dashboard filters")
branches = sorted(df["branch"].unique())
categories = sorted(df["category"].unique())
types = sorted(df["type"].unique())
sel_branches = st.sidebar.multiselect("Branch", branches, default=branches)
sel_categories = st.sidebar.multiselect("Category", categories, default=categories)
sel_types = st.sidebar.multiselect("Product type", types, default=types)
min_month, max_month = df["month"].min().date(), df["month"].max().date()
date_range = st.sidebar.date_input("Month range", value=(min_month, max_month), min_value=min_month, max_value=max_month)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = pd.Timestamp(min_month), pd.Timestamp(max_month)

f = df[df["branch"].isin(sel_branches) & df["category"].isin(sel_categories) & df["type"].isin(sel_types)]
f = f[(f["month"] >= start) & (f["month"] <= end)].copy()
if f.empty:
    st.warning("No records match the selected filters.")
    st.stop()

f["revenue"] = f["revenue_corrected"]
f["cogs"] = f["cost_of_goods_inr"]
revenue = f["revenue"].sum()
cogs = f["cogs"].sum()
margin = (revenue-cogs)/revenue if revenue else 0
units = f["units_sold"].sum()
stockouts = f["stockout_days"].sum()
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Revenue", f"₹{revenue:,.0f}")
c2.metric("Gross margin", f"{margin:.1%}")
c3.metric("Units sold", f"{units:,.0f}")
c4.metric("Stockout days", f"{stockouts:,.0f}")
c5.metric("Sales records", f"{len(f):,}")

monthly = f.groupby("month", as_index=False).agg(revenue=("revenue","sum"), cogs=("cogs","sum"))
monthly["gross_profit"] = monthly["revenue"]-monthly["cogs"]
monthly["margin_pct"] = monthly["gross_profit"]/monthly["revenue"]
monthly["month_label"] = monthly["month"].dt.strftime("%b %Y")
left,right = st.columns(2)
with left:
    st.subheader("Revenue trend")
    fig = px.line(monthly, x="month_label", y="revenue", markers=True, labels={"month_label":"Month","revenue":"Revenue (₹)"})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Gross margin trend")
    fig = px.line(monthly, x="month_label", y="margin_pct", markers=True, labels={"month_label":"Month","margin_pct":"Gross margin"})
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Branch performance")
b = f.groupby("branch", as_index=False).agg(revenue=("revenue","sum"), cogs=("cogs","sum"), units=("units_sold","sum"), stockout_days=("stockout_days","sum"))
b["margin_pct"] = (b["revenue"]-b["cogs"])/b["revenue"]
fig = px.bar(b.sort_values("revenue",ascending=False), x="branch", y="revenue", color="margin_pct", labels={"revenue":"Revenue (₹)","branch":"Branch","margin_pct":"Gross margin"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("Generic vs branded")
t = f.groupby("type", as_index=False).agg(units=("units_sold","sum"), revenue=("revenue","sum"), cogs=("cogs","sum"))
t["margin_pct"] = (t["revenue"]-t["cogs"])/t["revenue"]
a,bcol = st.columns(2)
with a:
    st.plotly_chart(px.bar(t, x="type", y="units", color="type", labels={"units":"Units sold","type":"Product type"}), use_container_width=True)
with bcol:
    fig = px.bar(t, x="type", y="margin_pct", color="type", labels={"margin_pct":"Gross margin","type":"Product type"})
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)
st.dataframe(t.assign(margin_pct=t["margin_pct"].map(lambda x:f"{x:.1%}")), use_container_width=True, hide_index=True)

st.subheader("Product contribution")
p = f.groupby(["product","category","type"], as_index=False).agg(units=("units_sold","sum"), revenue=("revenue","sum"), cogs=("cogs","sum"), stockout_days=("stockout_days","sum"), stock_months=("stockout_days",lambda x:(x>0).sum()))
p["gross_margin_pct"] = (p["revenue"]-p["cogs"])/p["revenue"]
p["revenue_share_pct"] = p["revenue"]/p["revenue"].sum()
top = p.nlargest(10,"revenue")
fig = px.bar(top.sort_values("revenue"), x="revenue", y="product", orientation="h", color="type", labels={"revenue":"Revenue (₹)","product":"Product","type":"Product type"})
st.plotly_chart(fig, use_container_width=True)
st.caption(f"Top 10 products account for {top['revenue'].sum()/p['revenue'].sum():.1%} of filtered revenue.")

st.subheader("Category mix")
cat = f.groupby("category", as_index=False).agg(revenue=("revenue","sum"))
fig = px.pie(cat, names="category", values="revenue", hole=.45)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Stock priorities")
stock = p.sort_values(["stockout_days","units"],ascending=False).head(10)
st.dataframe(stock[["product","type","units","stockout_days","stock_months","revenue"]].rename(columns={"units":"Units sold","stockout_days":"Stockout days","stock_months":"Months with stockout","revenue":"Revenue (₹)"}), use_container_width=True, hide_index=True)
st.caption("Priorities are based on historical stockout exposure and units sold. Confirm supplier lead times and branch-level reorder points before operational changes.")

with st.expander("Data definitions and validation notes"):
    st.markdown("""
    - Revenue = units sold × selling price; source revenue mismatches were recalculated.
    - Cost of goods sold = units sold × unit cost.
    - Gross margin = (revenue − cost of goods sold) ÷ revenue (weighted at aggregate level).
    - Growth in the report compares October 2026 with October 2025.
    - Six negative-unit rows were excluded from sales KPIs; blank categories were mapped from the product master.
    - Cost-above-selling-price rows were retained and flagged, not automatically treated as data errors.
    """)
