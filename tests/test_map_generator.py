from types import SimpleNamespace

import pandas as pd
from ui.map_generator import generate_uk_map


def test_generate_uk_map_creates_map(mocker):
    """Verify that a map HTML file is generated when valid coordinates exist."""

    df = pd.DataFrame(
        [
            {
                "borrower_name": "Smith",
                "risk_grade": "High Risk",
                "amount": 10000,
                "outcode": "LS1",
            }
        ]
    )

    fake_location = SimpleNamespace(
        latitude=53.8,
        longitude=-1.5,
    )

    mocker.patch(
        "ui.map_generator.nomi.query_postal_code",
        return_value=fake_location,
    )

    save_mock = mocker.patch(
        "folium.Map.save"
    )

    generate_uk_map(df)

    save_mock.assert_called_once_with(
        "loan_risk_map.html"
    )


def test_generate_uk_map_handles_missing_coordinates(mocker):
    """
    Verify that invalid outcodes trigger 
    a warning and map generation continues.
    """

    df = pd.DataFrame(
        [
            {
                "borrower_name": "Johnathan",
                "risk_grade": "Safe",
                "amount": 5000,
                "outcode": "ZZ999",
            }
        ]
    )

    fake_location = SimpleNamespace(
        latitude=float("nan"),
        longitude=float("nan"),
    )

    mocker.patch(
        "ui.map_generator.nomi.query_postal_code",
        return_value=fake_location,
    )

    save_mock = mocker.patch(
        "folium.Map.save"
    )

    print_mock = mocker.patch(
        "builtins.print"
    )

    generate_uk_map(df)

    save_mock.assert_called_once()

    print_mock.assert_any_call(
        "⚠️ Warning: Couldn't find coordinates for outcode: ZZ999"
    )