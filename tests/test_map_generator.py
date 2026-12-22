from types import SimpleNamespace

import pandas as pd

from ui.map_generator import (
    calculate_threshold_proximity,
    create_borrower_popup,
    generate_uk_map,
)


def test_generate_uk_map_creates_map(mocker):
    """Verify that a map HTML file is generated when valid coordinates exist."""
    df = pd.DataFrame([
        {"borrower_name": "Smith", "risk_grade": "High Risk", "amount": 10000, "outcode": "LS1"}
    ])
    fake_location = SimpleNamespace(latitude=53.8, longitude=-1.5)
    mocker.patch("ui.map_generator.nomi.query_postal_code", return_value=fake_location)
    save_mock = mocker.patch("folium.Map.save")

    generate_uk_map(df)

    save_mock.assert_called_once_with("loan_risk_map.html")


def test_generate_uk_map_handles_missing_coordinates(mocker):
    """Invalid outcodes warn without preventing map generation."""
    df = pd.DataFrame([
        {"borrower_name": "Johnathan", "risk_grade": "Safe", "amount": 5000, "outcode": "ZZ999"}
    ])
    fake_location = SimpleNamespace(latitude=float("nan"), longitude=float("nan"))
    mocker.patch("ui.map_generator.nomi.query_postal_code", return_value=fake_location)
    save_mock = mocker.patch("folium.Map.save")
    print_mock = mocker.patch("builtins.print")

    generate_uk_map(df)

    save_mock.assert_called_once()
    print_mock.assert_any_call("⚠️ Warning: Couldn't find coordinates for outcode: ZZ999")


def test_generated_map_contains_risk_legend(mocker, tmp_path, monkeypatch):
    """Regression: the saved HTML includes all three correct risk colours and score bands."""
    monkeypatch.chdir(tmp_path)
    df = pd.DataFrame([
        {"borrower_name": "Smith", "risk_grade": "High Risk", "amount": 10000, "outcode": "LS1"},
        {"borrower_name": "Jones", "risk_grade": "Caution", "amount": 8000, "outcode": "LS1"},
        {"borrower_name": "Taylor", "risk_grade": "Safe", "amount": 5000, "outcode": "LS1"},
    ])
    mocker.patch(
        "ui.map_generator.nomi.query_postal_code",
        return_value=SimpleNamespace(latitude=53.8, longitude=-1.5),
    )

    generate_uk_map(df)

    html = (tmp_path / "loan_risk_map.html").read_text(encoding="utf-8")
    assert html.count('id="loan-risk-legend"') == 1
    assert "Loan Risk Legend" in html
    assert "High Risk (&gt;70% to 100%)" in html
    assert "Caution (&gt;40% to 70%)" in html
    assert "Safe (0% to 40%)" in html
    for color in ("red", "orange", "green"):
        assert f"background-color:{color};" in html
        assert f'"fillColor": "{color}"' in html


def test_legend_present_when_coordinates_are_missing(mocker, tmp_path, monkeypatch):
    """The explanatory key must not disappear when all outcodes are invalid."""
    monkeypatch.chdir(tmp_path)
    df = pd.DataFrame([
        {"borrower_name": "Johnathan", "risk_grade": "Safe", "amount": 5000, "outcode": "ZZ999"}
    ])
    mocker.patch(
        "ui.map_generator.nomi.query_postal_code",
        return_value=SimpleNamespace(latitude=float("nan"), longitude=float("nan")),
    )

    generate_uk_map(df)

    html = (tmp_path / "loan_risk_map.html").read_text(encoding="utf-8")
    assert 'id="loan-risk-legend"' in html
    assert "High Risk (&gt;70% to 100%)" in html
    assert "Caution (&gt;40% to 70%)" in html
    assert "Safe (0% to 40%)" in html


def test_risk_layers_are_toggleable(mocker, tmp_path, monkeypatch):
    """
    Verify that all three risk categories have independent
    layers and that the filtering control is generated.
    """

    monkeypatch.chdir(tmp_path)

    df = pd.DataFrame([
        {
            "borrower_name": "Smith",
            "risk_grade": "High Risk",
            "amount": 10000,
            "outcode": "LS1",
        },
        {
            "borrower_name": "Jones",
            "risk_grade": "Caution",
            "amount": 8000,
            "outcode": "LS1",
        },
        {
            "borrower_name": "Taylor",
            "risk_grade": "Safe",
            "amount": 5000,
            "outcode": "LS1",
        },
    ])

    mocker.patch(
        "ui.map_generator.nomi.query_postal_code",
        return_value=SimpleNamespace(
            latitude=53.8,
            longitude=-1.5,
        ),
    )

    generate_uk_map(df)

    html = (
        tmp_path / "loan_risk_map.html"
    ).read_text(encoding="utf-8")

    # Verify the filtering control exists
    assert "L.control.layers(" in html

    # Verify all three risk categories are available
    for grade in ("High Risk", "Caution", "Safe"):
        assert f'"{grade}"' in html

    # Verify three independent layers were generated
    assert html.count("L.featureGroup(") == 3

    # Verify all three borrower markers were generated
    assert html.count("L.circleMarker(") == 3

    # Ensure the existing legend is preserved
    assert "loan-risk-legend" in html


def test_empty_map_still_has_risk_filters(
    mocker,
    tmp_path,
    monkeypatch,
):
    """
    Verify that filtering controls remain available
    when the borrower DataFrame is empty.
    """

    monkeypatch.chdir(tmp_path)

    df = pd.DataFrame(
        columns=[
            "borrower_name",
            "risk_grade",
            "amount",
            "outcode",
        ]
    )

    generate_uk_map(df)

    html = (
        tmp_path / "loan_risk_map.html"
    ).read_text(encoding="utf-8")

    # Verify filtering control exists
    assert "L.control.layers(" in html

    # Verify all categories remain available
    for grade in ("High Risk", "Caution", "Safe"):
        assert f'"{grade}"' in html

    # Verify the legend remains present
    assert "loan-risk-legend" in html


def test_borrower_popup_contains_financial_details():
    """Verify that borrower details are correctly formatted."""

    row = pd.Series({
        "borrower_name": "Test Borrower",
        "risk_grade": "High Risk",
        "risk_score": 0.875,
        "amount": 287419.33,
        "credit_score": 520,
        "debt_to_income": 0.68,
        "outcode": "LN1",
    })

    popup = create_borrower_popup(row)
    html = popup.html.render()

    assert "Test Borrower" in html
    assert "High Risk" in html
    assert "87.5" in html
    assert "287,419.33" in html
    assert "520" in html
    assert "0.68" in html
    assert "LN1" in html


def test_borrower_popup_handles_missing_optional_fields():
    """Verify that missing financial information is handled."""

    row = pd.Series({
        "borrower_name": "Test Borrower",
        "risk_grade": "Safe",
        "amount": 5000,
        "outcode": "LS1",
    })

    popup = create_borrower_popup(row)
    html = popup.html.render()

    assert "Test Borrower" in html
    assert "5,000.00" in html
    assert "N/A" in html


def test_borrower_popup_escapes_html():
    """Ensure borrower names cannot inject arbitrary HTML."""

    row = pd.Series({
        "borrower_name": "<script>alert(1)</script>",
        "risk_grade": "Safe",
        "amount": 5000,
        "outcode": "LS1",
    })

    popup = create_borrower_popup(row)
    html = popup.html.render()

    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_risk_clusters_are_created(mocker, tmp_path, monkeypatch):
    """Verify that each risk category has its own marker cluster."""

    monkeypatch.chdir(tmp_path)

    df = pd.DataFrame([
        {
            "borrower_name": "Smith",
            "risk_grade": "High Risk",
            "amount": 10000,
            "outcode": "LS1",
        },
        {
            "borrower_name": "Jones",
            "risk_grade": "Caution",
            "amount": 8000,
            "outcode": "LS1",
        },
        {
            "borrower_name": "Taylor",
            "risk_grade": "Safe",
            "amount": 5000,
            "outcode": "LS1",
        },
    ])

    mocker.patch(
        "ui.map_generator.nomi.query_postal_code",
        return_value=SimpleNamespace(
            latitude=53.8,
            longitude=-1.5,
        ),
    )

    generate_uk_map(df)

    html = (
        tmp_path / "loan_risk_map.html"
    ).read_text(encoding="utf-8")

    # Three risk-category feature groups
    assert html.count("L.featureGroup(") == 3

    # Three marker clusters
    assert html.count("L.markerClusterGroup(") == 3

    # Three borrower markers
    assert html.count("L.circleMarker(") == 3

    # Filtering control remains available
    assert "L.control.layers(" in html

    # Existing legend remains available
    assert "loan-risk-legend" in html


def test_safe_threshold_proximity():
    """Safe borrowers should show distance to Caution."""

    result = calculate_threshold_proximity(0.35)

    assert result == "5.0 points to Caution"


def test_caution_threshold_proximity():
    """Caution borrowers should show distance to High Risk."""

    result = calculate_threshold_proximity(0.65)

    assert result == "5.0 points to High Risk"


def test_high_risk_threshold_proximity():
    """High-risk borrowers have no higher category."""

    result = calculate_threshold_proximity(0.84)

    assert result == "Already in highest category"


def test_threshold_boundaries():
    """Verify the exact boundaries of the risk categories."""

    assert calculate_threshold_proximity(0.40) == (
        "0.0 points to Caution"
    )

    assert calculate_threshold_proximity(0.70) == (
        "0.0 points to High Risk"
    )


def test_missing_risk_score():
    """Missing scores should not cause errors."""

    assert calculate_threshold_proximity(None) == "N/A"
    assert calculate_threshold_proximity(float("nan")) == "N/A"


def test_invalid_risk_score():
    """Scores outside the model's range should be rejected."""

    assert calculate_threshold_proximity(-0.1) == "N/A"
    assert calculate_threshold_proximity(1.5) == "N/A"