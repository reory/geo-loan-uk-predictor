import folium
import pgeocode
import pandas as pd
import random
from models.predictor import calculate_loan_risks

# Use coordinates from our test UK outcodes
nomi = pgeocode.Nominatim('gb')

def generate_uk_map(df):
    """Create a HTML map showing loan risk across the UK."""

    # Initialize the folium map
    uk_map = folium.Map(
        location=[54.5, -3.0], 
        zoom_start=7,
        tiles="CartoDB positron"
    )

    for index, row in df.iterrows(): #type:ignore
        outcode = str(row['outcode']).upper().strip()

        # Look up coordinates dynamically
        data = nomi.query_postal_code(outcode)

        if not pd.isna(data.latitude): #type:ignore
            lat, lon = data.latitude, data.longitude

            # Pick color based on risk grade
            Color = (
                "red" if row['risk_grade'] == 'High Risk' else 
                "orange"if row['risk_grade'] == 'Caution' else 
                "green"
            )

            # Create a tiny spread so 610 people don't hide behind each other
            lat_j = lat + random.uniform(-0.02, 0.02)
            lon_j = lon + random.uniform(-0.02, 0.02)

            # Add a circle marker for each borrower
            folium.CircleMarker(
                location=[lat_j, lon_j], #type:ignore
                radius=8,
                popup=(
                    f"<b>Borrower:</b> {row['borrower_name']}<br>"
                    f"<b>Risk:</b> {row['risk_grade']}<br>"
                    f"<b>Amount:</b> £{row['amount']}<br>"
                    f"<b>Outcode:</b> {outcode}"
                ),
                color=Color,
                fill=True,
                fill_color=Color,
                fill_opacity=0.5
        ).add_to(uk_map)
            
        else:
            print(f"⚠️ Warning: Couldn't find coordinates for outcode: {outcode}")

    # Save map as an HTML file
    uk_map.save("loan_risk_map.html")
    print("🗺️ Map Generated!")