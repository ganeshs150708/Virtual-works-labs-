import pandas as pd
import matplotlib.pyplot as plt
import folium
from folium.plugins import HeatMap
import os

# Create output folder
os.makedirs("outputs", exist_ok=True)

# Load dataset
df = pd.read_csv("data/sales_data.csv")

# ----------------------------------
# 1. DATA ANALYSIS
# ----------------------------------

# Calculate sales per store
df["sales_per_store"] = (
    df["sales"] / df["stores"].clip(lower=1)
)

# Calculate customers per store
df["customers_per_store"] = (
    df["customers"] / df["stores"].clip(lower=1)
)

# Normalize values between 0 and 1
def normalize(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(0.5, index=series.index)

    return (series - minimum) / (maximum - minimum)


# Demand score based on sales and customers
df["demand_score"] = (
    0.55 * normalize(df["sales"])
    + 0.45 * normalize(df["customers"])
)

# Low business presence score
df["low_presence_score"] = (
    1 - normalize(df["stores"])
)

# Calculate expansion opportunity score
df["opportunity_score"] = (
    0.75 * df["demand_score"]
    + 0.25 * df["low_presence_score"]
) * 100

# Classify regions
def classify(score):
    if score >= 65:
        return "High"
    elif score >= 40:
        return "Medium"
    else:
        return "Low"

df["opportunity_level"] = (
    df["opportunity_score"].apply(classify)
)

# ----------------------------------
# 2. REGION SUMMARY CSV
# ----------------------------------

summary = df.sort_values(
    by="opportunity_score",
    ascending=False
)

summary.to_csv(
    "outputs/region_summary.csv",
    index=False
)

print("Region summary created!")

# ----------------------------------
# 3. HIGH OPPORTUNITY REGIONS CSV
# ----------------------------------

high_opportunity = df[
    df["opportunity_level"] == "High"
]

high_opportunity.to_csv(
    "outputs/high_opportunity_regions.csv",
    index=False
)

print("High opportunity regions created!")

# ----------------------------------
# 4. SALES BY REGION CHART
# ----------------------------------

sales_data = df.sort_values(
    by="sales",
    ascending=True
)

plt.figure(figsize=(10, 6))

plt.barh(
    sales_data["region"],
    sales_data["sales"]
)

plt.xlabel("Sales Amount")
plt.ylabel("Region")

plt.title("Sales by Region")

plt.tight_layout()

plt.savefig(
    "outputs/sales_by_region.png",
    dpi=150
)

plt.close()

print("Sales chart created!")

# ----------------------------------
# 5. INTERACTIVE GEOGRAPHICAL MAP
# ----------------------------------

# Center map using dataset coordinates
center_lat = df["latitude"].mean()
center_lon = df["longitude"].mean()

map_object = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=11,
    tiles="CartoDB positron"
)

# Add sales heatmap
heat_data = df[
    ["latitude", "longitude", "sales"]
].values.tolist()

HeatMap(
    heat_data,
    radius=25,
    blur=18
).add_to(map_object)

# Marker colors
colors = {
    "High": "red",
    "Medium": "orange",
    "Low": "green"
}

# Add regional markers
for _, row in df.iterrows():

    popup_text = f"""
    <b>Region:</b> {row['region']}<br>
    <b>Sales:</b> ₹{row['sales']:,.0f}<br>
    <b>Customers:</b> {row['customers']}<br>
    <b>Stores:</b> {row['stores']}<br>
    <b>Opportunity Score:</b>
    {row['opportunity_score']:.2f}<br>
    <b>Opportunity:</b>
    {row['opportunity_level']}
    """

    folium.CircleMarker(
        location=[
            row["latitude"],
            row["longitude"]
        ],
        radius=8,
        color=colors[row["opportunity_level"]],
        fill=True,
        fill_color=colors[row["opportunity_level"]],
        fill_opacity=0.7,
        popup=folium.Popup(
            popup_text,
            max_width=300
        ),
        tooltip=row["region"]
    ).add_to(map_object)

# Save map
map_object.save(
    "outputs/expansion_map.html"
)

print("Interactive map created!")

# ----------------------------------
# PROJECT COMPLETED
# ----------------------------------

print("\nAll 4 project outputs generated successfully!")

print("""
1. outputs/expansion_map.html
2. outputs/region_summary.csv
3. outputs/high_opportunity_regions.csv
4. outputs/sales_by_region.png
""")