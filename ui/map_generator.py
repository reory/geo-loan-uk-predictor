import random
from html import escape

import folium
import pandas as pd
import pgeocode
from branca.element import Element, Figure
from folium.plugins import MarkerCluster

# Use coordinates from our test UK outcodes
nomi = pgeocode.Nominatim('gb')

def calculate_threshold_proximity(risk_score):
    """Calculate how close a borrower is to the next higher risk category."""

    if risk_score is None:
        return "N/A"

    try:
        score = float(risk_score)
    except (ValueError, TypeError, OverflowError):
        return "N/A"

    if not 0 <= score <= 1:
        return "N/A"

    if score <= 0.40:
        distance = (0.40 - score) * 100
        return f"{distance:.1f} points to Caution"

    if score <= 0.70:
        distance = (0.70 - score) * 100
        return f"{distance:.1f} points to High Risk"

    return "Already in highest category"


def create_borrower_popup(row):
    """Create a formatted popup containing borrower risk information."""


    def optional_number(column, formatter):

        if column not in row or pd.isna(row[column]):
            return "N/A"

        try:
            return formatter(float(row[column]))
        except (ValueError, TypeError, OverflowError):
            return "N/A"

    name = escape(str(row["borrower_name"]))
    grade = escape(str(row["risk_grade"]))
    outcode = escape(str(row["outcode"]).upper().strip())

    amount = optional_number(
        "amount",
        lambda value: f"£{value:,.2f}",
    )

    risk_score = optional_number(
        "risk_score",
        lambda value: f"{value * 100:.1f} / 100",
    )
    # Calculate distance to the next risk category
    threshold_proximity = calculate_threshold_proximity(
        row.get("risk_score")
    )

    credit_score = optional_number(
        "credit_score",
        lambda value: f"{value:.0f}",
    )

    dti = optional_number(
        "debt_to_income",
        lambda value: f"{value:.2f}",
    )

    popup_html = f"""
    <div style="
        width: 260px;
        max-width: 100%;
        font-family: Arial, sans-serif;
        font-size: 13px;
        line-height: 1.7;
        color: #222;
    ">
        <div style="
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 10px;
            border-bottom: 1px solid #ddd;
            padding-bottom: 6px;
            overflow-wrap: anywhere;
        ">
            {name}
        </div>

        <div><b>Risk Grade:</b> {grade}</div>
        <div><b>Model Risk Score:</b> {risk_score}</div>
        <div><b>Next Risk Threshold:</b> {threshold_proximity}</div>
        <div><b>Loan Amount:</b> {amount}</div>
        <div><b>Credit Score:</b> {credit_score}</div>
        <div><b>Debt-to-Income:</b> {dti}</div>
        <div><b>Outcode:</b> {outcode}</div>
    </div>
    """

    return folium.Popup(
        popup_html,
        max_width=320,
    )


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

    # Create a separate cluster inside each risk category.
    # This preserves independent risk filtering.
    risk_clusters = {
        grade: MarkerCluster(
            name=f"{grade} Borrowers",
            control=False,
        ).add_to(risk_layers[grade])
        for grade in risk_layers
    }

    for _, row in df.iterrows():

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
                popup=create_borrower_popup(row),
                color=Color,
                fill=True,
                fill_color=Color,
                fill_opacity=0.5
        # IMPORTANT:
        # Add the marker to its risk layer, not directly to the map.
        ).add_to(risk_clusters[grade])
            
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