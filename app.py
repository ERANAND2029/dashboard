import os

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

# ------------------------
# 1. LOAD DATASET
# ------------------------

DATA_URL = (
    "https://raw.githubusercontent.com/Coding-with-Adam/Dash-by-Plotly/"
    "master/Other/Monterrey/airbnb.csv"
)

df = pd.read_csv(DATA_URL)

print("Data Loaded Successfully")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

# ------------------------
# 2. DATA CLEANING
# ------------------------

required_columns = ["latitude", "longitude", "price", "minimum_nights"]

missing = [c for c in required_columns if c not in df.columns]
if missing:
    raise ValueError(f"Missing Column in Dataset: {missing}")

for col in required_columns:
    if col == "price":
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(r"[^\d.]", "", regex=True),
            errors="coerce",
        )
    else:
        df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=required_columns)

# Remove invalid geographic locations
df = df[df["latitude"].between(-90, 90) & df["longitude"].between(-180, 180)]

print("Clean Dataset:", df.shape)
print(df.head())

if df.empty:
    raise ValueError("No Valid Record Found in Dataset")

# ------------------------
# 3. CREATE DASH APP
# ------------------------

app = Dash(__name__)
app.title = "Airbnb Listings - Monterrey"
server = app.server  # WSGI entrypoint for Gunicorn on Render

max_price = max(1000, int(df["price"].max()))

app.layout = html.Div(
    [
        html.H1("Airbnb Listings - Monterrey", style={"textAlign": "center"}),
        html.H3("Select Minimum Nights"),
        dcc.Slider(
            id="night-slider",
            min=1,
            max=30,
            step=1,
            value=3,
            marks={i: str(i) for i in range(1, 31, 5)},
        ),
        html.Br(),
        html.H3("Select Price Range"),
        dcc.RangeSlider(
            id="price-slider",
            min=0,
            max=max_price,
            value=[0, min(2500, max_price)],
            step=100,
            marks=None,
            tooltip={"placement": "bottom", "always_visible": True},
        ),
        html.Br(),
        html.Div(id="count", style={"fontWeight": "bold", "marginBottom": "10px"}),
        dcc.Graph(id="airbnb-map", style={"height": "700px"}),
    ],
    style={"padding": "30px", "maxWidth": "1200px", "margin": "0 auto"},
)


# ------------------------
# 4. CALLBACK
# ------------------------


@app.callback(
    Output("airbnb-map", "figure"),
    Output("count", "children"),
    Input("night-slider", "value"),
    Input("price-slider", "value"),
)
def update_graph(nights, price_range):
    dff = df[
        (df["minimum_nights"] >= nights)
        & (df["price"] >= price_range[0])
        & (df["price"] <= price_range[1])
    ]

    if dff.empty:
        fig = px.scatter_geo(title="No Listings Found. Change Filters")
        fig.update_layout(height=700)
        return fig, "No Records Found"

    fig = px.scatter_geo(
        dff,
        lat="latitude",
        lon="longitude",
        color="price",
        hover_name="name" if "name" in dff.columns else None,
        hover_data=(
            ["minimum_nights", "room_type"]
            if "room_type" in dff.columns
            else ["minimum_nights"]
        ),
        color_continuous_scale="Sunset",
        projection="mercator",
        title="Airbnb Property Locations",
        height=700,
    )

    fig.update_geos(
        fitbounds="locations",
        visible=True,
        showcountries=True,
        showland=True,
        showocean=True,
    )

    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))

    return fig, f"Total Listings Displayed: {len(dff)}"


# ------------------------
# 5. RUN APP
# ------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8006))
    debug = os.environ.get("RENDER", "").lower() != "true"
    app.run(debug=debug, host="0.0.0.0", port=port)
