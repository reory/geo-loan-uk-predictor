import os
import sqlite3
import subprocess
import time
import warnings

import flet as ft
from tqdm import tqdm

from database.queries import (
    add_single_borrower,
    delete_loan_from_db,
    update_loan_risk_scores,
)
from models.predictor import calculate_loan_risks
from ui.app_layout import build_table_rows, get_app_layout
from ui.map_generator import generate_uk_map

# Silence terminal noise
warnings.filterwarnings("ignore")


def boot_system():
    """Terminal-only boot sequence before the UI starts."""

    steps = [
        "Configuring UI",
        "Connecting to MySQL",
        "Checking Map Data",
        "Finalizing Layout",
    ]

    print("\n🚀 Initializing Geo-Loan Engine...")
    for step in tqdm(steps, desc="System Booting", colour="green"):
        if "MySQL" in step:
            # test the connection silently here
            from database.connection import get_connection

            conn = get_connection()
            if conn:
                conn.close()
        time.sleep(0.5)
    print("\n✅ Boot Complete. Launching GUI...\n")


def main(page: ft.Page):
    """Initializes the Flet app and manages the global UI state."""

    # Modern Window Configuration
    page.title = "Geo Loan UK Predictor"
    page.window.width = 1200
    page.window.height = 700
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.Colors.BLACK87
    page.padding = 40
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # UI status element
    status_text = ft.Text("System Ready", color=ft.Colors.BLACK)

    def open_delete_dialog(loan_id, borrower_name):
        """The 'Safety Catch' popup to prevent accidental deletion."""

        def confirm_delete(e):
            """
            Handle a delete-confirmation event and trigger the
            appropriate action.
            """

            if delete_loan_from_db(loan_id):
                # Refresh table with the popup trigger attached to new rows
                data_table.rows = build_table_rows(open_delete_dialog)
                page.snack_bar = ft.SnackBar(
                    ft.Text(f"Successfully removed {borrower_name}")
                )
                page.snack_bar.open = True
                confirm_dialog.open = False
                status_text.value = "🚮 Record Deleted"
                page.update()

        def close_dlg(e):
            """
            Closes the active modal dialog and refreshes the Flet UI overlay.
            """

            confirm_dialog.open = False
            page.update()

        # Type-hinting the list as ft.Control to satisfy strict linters
        dialog_actions: list[ft.Control] = [
            ft.TextButton("Cancel", on_click=close_dlg),
            ft.ElevatedButton(
                "Yes, Delete",
                on_click=confirm_delete,
                elevation=5,
                bgcolor=ft.Colors.RED_ACCENT_100,
                color=ft.Colors.WHITE,
            ),
        ]

        confirm_dialog = ft.AlertDialog(
            modal=True,
            bgcolor=ft.Colors.GREY_50,
            title=ft.Text("Please Confirm Deletion"),
            content=ft.Text(
                f"Are you sure you want to delete {borrower_name}? "
                "This action is irreversible!"
            ),
            actions=dialog_actions,
        )

        page.overlay.append(confirm_dialog)
        confirm_dialog.open = True
        page.update()

    def launch_analysis(e):
        """
        Initializes the data pipeline from MySQL
        backend to the interactive map.
        """

        status_text.value = "⏲️ Running SciPy Analysis and saving to database."
        page.update()
        try:
            # Run the actual math and get the Pandas dataframe
            df_with_risks = calculate_loan_risks()

            # Save the credit risk scores into MySQL db.
            update_loan_risk_scores(df_with_risks)

            # Pass the df_with_risks directly into the function.
            generate_uk_map(df_with_risks)

            # Tell the UI to go get fresh data from MySQL
            data_table.rows = build_table_rows(open_delete_dialog)
            page.update()

            # Open the file
            map_path = os.path.abspath("loan_risk_map.html")
            if os.name == "nt":  # Windows
                os.startfile(map_path)
            else:  # macOS/Linux
                subprocess.run(["open", map_path], check=False)

            status_text.value = "✅ Success: Map Generated and Scores Saved!"
            status_text.color = ft.Colors.GREEN_ACCENT
        except (OSError, ValueError, RuntimeError) as ex:
            status_text.value = f"🛑 Error: {ex!s}"
            status_text.color = ft.Colors.RED_ACCENT
        page.update()

    def show_add_modal(e):
        """Overlay for entering new client details."""

        name_box = ft.TextField(label="Borrower Name")
        amount_box = ft.TextField(label="Loan Amount (£)", prefix_text="£")
        outcode_box = ft.TextField(label="UK Outcode (e.g., LS1)")
        credit_box = ft.TextField(label="Credit Score (300-850)")
        dti_box = ft.TextField(label="DTI Ratio (0.1-1.0)")
        years_box = ft.TextField(label="Years Employed", hint_text="e.g., 5")

        def save_data(ev):
            """
            Validates new input and
            saves new borrower data to MySQL backend.
            """

            try:
                success = add_single_borrower(
                    name=name_box.value,
                    amount=float(amount_box.value),  # type:ignore
                    outcode=outcode_box.value,
                    credit_score=int(credit_box.value),  # type:ignore
                    years_employed=int(years_box.value),  # type:ignore
                    dti=float(dti_box.value),  # type:ignore
                )
                if success:
                    modal.open = False
                    data_table.rows = build_table_rows(open_delete_dialog)
                    status_text.value = f"👤 Added: {name_box.value}"
                    status_text.color = ft.Colors.BLUE_700
                    page.update()
            except (ValueError, TypeError, sqlite3.Error):
                status_text.value = "⚠️ Error: Check input format"
                status_text.color = ft.Colors.RED_700
                page.update()

        modal = ft.AlertDialog(
            title=ft.Text("New Loan Application"),
            content=ft.Column(
                [name_box, amount_box, outcode_box, credit_box, dti_box, years_box],
                tight=True,
                width=400,
            ),
            actions=[
                ft.TextButton(
                    "Cancel",
                    on_click=lambda _: setattr(modal, "open", False) or page.update(),
                ),
                ft.ElevatedButton(
                    "Save to Database",
                    on_click=save_data,
                    bgcolor=ft.Colors.BLACK,
                    color=ft.Colors.WHITE,
                ),
            ],
        )
        page.overlay.append(modal)
        modal.open = True
        page.update()

    # Build and Add Layout
    # Note: passing open_delete_dialog so the UI hooks up the popups
    layout, data_table = get_app_layout(
        launch_analysis, show_add_modal, status_text, open_delete_dialog
    )
    page.add(layout)


if __name__ == "__main__":
    boot_system()  # This runs the tqdm progress bar first
    ft.app(target=main)
