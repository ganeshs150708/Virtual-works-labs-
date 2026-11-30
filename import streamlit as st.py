import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Geospatial Business Dashboard",
    page_icon="🌍",
    layout="wide"
)

# ----------------------------------
# LOAD DATA
# ----------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("data/sales_data.csv")

    required_columns = [
        "region",
        "latitude",
        "longitude",
        "sales",
        "customers",
        "stores"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    return df


df = load_data()

# ----------------------------------
# DATA ANALYSIS
# ----------------------------------

def normalize(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(
            0.5,
            index=series.index
        )

    return (
        (series - minimum)
        / (maximum - minimum)
    )


df["sales_per_store"] = (
    df["sales"] / df["stores"].clip(lower=1)
)

df["customers_per_store"] = (
    df["customers"] / df["stores"].clip(lower=1)
)

df["demand_score"] = (
    0.55 * normalize(df["sales"])
    + 0.45 * normalize(df["customers"])
)

df["low_presence_score"] = (
    1 - normalize(df["stores"])
)

df["opportunity_score"] = (
    0.75 * df["demand_score"]
    + 0.25 * df["low_presence_score"]
) * 100


def classify(score):
    if score >= 65:
        return "High"
    elif score >= 40:
        return "Medium"
    return "Low"


df["opportunity_level"] = (
    df["opportunity_score"].apply(classify)
)

# ----------------------------------
# DASHBOARD TITLE
# ----------------------------------

st.title("🌍 Geospatial Business Expansion Dashboard")

st.markdown(
    """
    Analyze regional sales, customer demand,
    business presence, and expansion opportunities.
    """
)

st.divider()

# ----------------------------------
# SIDEBAR FILTERS
# ----------------------------------

st.sidebar.header("Dashboard Filters")

selected_regions = st.sidebar.multiselect(
    "Select Regions",
    options=sorted(df["region"].unique()),
    default=sorted(df["region"].unique())
)

selected_levels = st.sidebar.multiselect(
    "Opportunity Level",
    options=["High", "Medium", "Low"],
    default=["High", "Medium", "Low"]
)

filtered_df = df[
    df["region"].isin(selected_regions)
    & df["opportunity_level"].isin(selected_levels)
]

if filtered_df.empty:
    st.warning(
        "No data available for the selected filters."
    )
    st.stop()

# ----------------------------------
# KPI CARDS
# ----------------------------------

total_sales = filtered_df["sales"].sum()
total_customers = filtered_df["customers"].sum()
total_stores = filtered_df["stores"].sum()

high_regions = len(
    filtered_df[
        filtered_df["opportunity_level"] == "High"
    ]
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Sales",
    f"₹{total_sales:,.0f}"
)

col2.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col3.metric(
    "Total Stores",
    f"{total_stores:,}"
)

col4.metric(
    "High Opportunity Regions",
    high_regions
)

st.divider()

# ----------------------------------
# SALES BY REGION
# ----------------------------------

st.subheader("Sales Performance")

col1, col2 = st.columns(2)

with col1:

    sales_chart = px.bar(
        filtered_df.sort_values(
            "sales",
            ascending=False
        ),
        x="region",
        y="sales",
        title="Sales by Region",
        color="sales",
        labels={
            "region": "Region",
            "sales": "Sales Amount"
        },
        hover_data=["customers", "stores"]
    )

    st.plotly_chart(
        sales_chart,
        use_container_width=True
    )

with col2:

    opportunity_chart = px.bar(
        filtered_df.sort_values(
            "opportunity_score",
            ascending=False
        ),
        x="region",
        y="opportunity_score",
        color="opportunity_level",
        title="Expansion Opportunity Score",
        labels={
            "region": "Region",
            "opportunity_score": "Score"
        },
        color_discrete_map={
            "High": "red",
            "Medium": "orange",
            "Low": "green"
        }
    )

    st.plotly_chart(
        opportunity_chart,
        use_container_width=True
    )

# ----------------------------------
# CUSTOMER ANALYSIS
# ----------------------------------

st.subheader("Customer Demand Analysis")

customer_chart = px.scatter(
    filtered_df,
    x="customers",
    y="sales",
    size="stores",
    color="opportunity_level",
    hover_name="region",
    title="Sales vs Customer Demand",
    labels={
        "customers": "Number of Customers",
        "sales": "Sales Amount",
        "stores": "Number of Stores"
    },
    color_discrete_map={
        "High": "red",
        "Medium": "orange",
        "Low": "green"
    }
)

st.plotly_chart(
    customer_chart,
    use_container_width=True
)

# ----------------------------------
# GEOGRAPHICAL MAP
# ----------------------------------

st.subheader("Geographical Sales Map")

center_lat = filtered_df["latitude"].mean()
center_lon = filtered_df["longitude"].mean()

geo_map = folium.Map(
    location=[
        center_lat,
        center_lon
    ],
    zoom_start=11,
    tiles="CartoDB positron"
)

# Sales heatmap
heat_data = filtered_df[
    ["latitude", "longitude", "sales"]
].values.tolist()

HeatMap(
    heat_data,
    radius=25,
    blur=18
).add_to(geo_map)

# Marker colors
colors = {
    "High": "red",
    "Medium": "orange",
    "Low": "green"
}

for _, row in filtered_df.iterrows():

    popup = f"""
    <b>Region:</b> {row['region']}<br>
    <b>Sales:</b> ₹{row['sales']:,.0f}<br>
    <b>Customers:</b> {row['customers']}<br>
    <b>Stores:</b> {row['stores']}<br>
    <b>Opportunity Score:</b>
    {row['opportunity_score']:.2f}<br>
    <b>Level:</b> {row['opportunity_level']}
    """

    folium.CircleMarker(
        location=[
            row["latitude"],
            row["longitude"]
        ],
        radius=8,
        color=colors[
            row["opportunity_level"]
        ],
        fill=True,
        fill_color=colors[
            row["opportunity_level"]
        ],
        fill_opacity=0.7,
        popup=folium.Popup(
            popup,
            max_width=300
        ),
        tooltip=row["region"]
    ).add_to(geo_map)

st_folium(
    geo_map,
    width=None,
    height=500,
    use_container_width=True
)

# ----------------------------------
# HIGH OPPORTUNITY REGIONS
# ----------------------------------

st.subheader("Business Expansion Recommendations")

recommendations = filtered_df[
    filtered_df["opportunity_level"] == "High"
].sort_values(
    "opportunity_score",
    ascending=False
)

if not recommendations.empty:

    st.success(
        f"{len(recommendations)} high-opportunity "
        "region(s) identified."
    )

    st.dataframe(
        recommendations[
            [
                "region",
                "sales",
                "customers",
                "stores",
                "opportunity_score",
                "opportunity_level"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No high-opportunity regions found "
        "for the current filters."
    )

# ----------------------------------
# ACTIONABLE INSIGHTS
# ----------------------------------

st.subheader("Actionable Insights")

best_region = filtered_df.loc[
    filtered_df["opportunity_score"].idxmax()
]

highest_sales_region = filtered_df.loc[
    filtered_df["sales"].idxmax()
]

lowest_stores_region = filtered_df.loc[
    filtered_df["stores"].idxmin()
]

st.markdown(
    f"""
    - **Best expansion candidate:** 
      {best_region['region']} with an opportunity
      score of {best_region['opportunity_score']:.1f}.

    - **Highest sales region:** 
      {highest_sales_region['region']} with
      ₹{highest_sales_region['sales']:,.0f} in sales.

    - **Lowest store presence:** 
      {lowest_stores_region['region']} with
      {lowest_stores_region['stores']} store(s).
    """
)

# ----------------------------------
# DOWNLOAD REPORT
# ----------------------------------

st.subheader("Download Regional Report")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Regional Analysis CSV",
    data=csv_data,
    file_name="geospatial_analysis_report.csv",
    mime="text/csv"
)

st.caption(
    "Geospatial Business Expansion Analysis | "
    "Interactive Dashboard"
)