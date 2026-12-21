import random

import folium
import pandas as pd
import pgeocode
from branca.element import Element, Figure

# Use coordinates from our test UK outcodes
nomi = pgeocode.Nominatim('gb')

def generate_uk_map(df):
    """Create a HTML map showing loan risk across the UK."""

    # Initialise the folium map
    uk_map = folium.Map(
        location=[54.5, -3.0], 
        zoom_start=7,
        tiles="Esri.WorldStreetMap"
    )

    # Create three independently selectable risk layers.
    # All categories are visible when the map first opens.
    risk_layers = {
        grade: folium.FeatureGroup(
            name=grade,
            show=True,
        ).add_to(uk_map)
        for grade in ("High Risk", "Caution", "Safe")
    }

    for index, row in df.iterrows():

        grade = str(row["risk_grade"])

        # Ignore unexpected risk categories
        if grade not in risk_layers:
            print(f"Warning: Skipping unknown risk grade: {grade}")
            continue

        outcode = str(row['outcode']).upper().strip()

        # Look up coordinates dynamically
        data = nomi.query_postal_code(outcode)

        if not pd.isna(data.latitude):

            lat, lon = data.latitude, data.longitude

            # Pick colour based on risk grade
            Color = (
                "red" if grade == 'High Risk' else 
                "orange" if grade == 'Caution' else 
                "green"
            )

            # Create a tiny spread so borrowers dont overlap
            lat_j = lat + random.uniform(-0.02, 0.02)
            lon_j = lon + random.uniform(-0.02, 0.02)

            # Add a circle marker for each borrower
            folium.CircleMarker(
                location=[lat_j, lon_j],
                radius=8,
                popup=(
                    f"<b>Borrower:</b> {row['borrower_name']}<br>"
                    f"<b>Risk:</b> {grade}<br>"
                    f"<b>Amount:</b> £{row['amount']}<br>"
                    f"<b>Outcode:</b> {outcode}"
                ),
                color=Color,
                fill=True,
                fill_color=Color,
                fill_opacity=0.5
        # IMPORTANT:
        # Add the marker to its risk layer, not directly to the map.
        ).add_to(risk_layers[grade])
            
        else:
            print(f"⚠️ Warning: Couldn't find coordinates for outcode: {outcode}")

    # Add the control after creating the risk layers.
    # Users can independently enable or disable each category.
    folium.LayerControl(
        position="topright",
        collapsed=False,
    ).add_to(uk_map)

    # Create the loan risk legend
    legend_html = """
    <div id="loan-risk-legend" style="
        position: fixed;
        bottom: 30px;
        right: 30px;
        z-index: 9999;
        background-color: white;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        font-family: Arial, sans-serif;
        font-size: 14px;
        color: #222;
    ">
        <strong>Loan Risk Legend</strong>

        <div style="margin-top: 10px;">
            <span style="background-color:red;">●</span>
            High Risk (&gt;70% to 100%)
        </div>

        <div style="margin-top: 6px;">
            <span style="background-color:orange;">●</span>
            Caution (&gt;40% to 70%)
        </div>

        <div style="margin-top: 6px;">
            <span style="background-color:green;">●</span>
            Safe (0% to 40%)
        </div>
    </div>
    """

    # Add legend to the HTML document
    root = uk_map.get_root()
    
    if not isinstance(root, Figure):
        raise TypeError("Expected a Branca figure as the map root")
        
    root.html.add_child(Element(legend_html))

    # Save map as an HTML file
    uk_map.save("loan_risk_map.html")
    print("🗺️ Map Generated!")