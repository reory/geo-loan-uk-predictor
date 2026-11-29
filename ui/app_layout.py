import flet as ft
from database.queries import get_loans_dataframe


def get_app_layout(launch_map_fn, add_borrower_fn, status_text, delete_fn):
    """Bridges the Backend logic with Flet UI components."""
    
    # Create the Table Rows
    data_rows = build_table_rows(delete_fn)

    # The Table Component (Sleek and Compact)
    data_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Name", size=12, weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Amount", size=12, weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Area", size=12, weight=ft.FontWeight.BOLD)),
            # Icon space for the fourth column in the side table
            ft.DataColumn(ft.Text("")), 
        ],
        rows=data_rows,
        heading_row_height=35,
        data_row_min_height=30,
        column_spacing=12,
    )

    # The Side Panel (The right area)
    # Using a semi-transparent white over the grey background
    side_panel = ft.Container(
        content=ft.Column([
            ft.Text("RECENT APPLICATIONS", 
                    weight=ft.FontWeight.BOLD, color=ft.Colors.BLACK87, size=14),
            ft.Divider(color=ft.Colors.BLACK12),
            ft.Column([data_table], scroll=ft.ScrollMode.AUTO, height=200)
        ], horizontal_alignment=ft.CrossAxisAlignment.START),
        bgcolor=ft.Colors.WHITE24,
        padding=15,
        border=ft.border.Border(
            top=ft.border.BorderSide(1, ft.Colors.BLACK12),
            right=ft.border.BorderSide(1, ft.Colors.BLACK12),
            bottom=ft.border.BorderSide(1, ft.Colors.BLACK12),
            left=ft.border.BorderSide(1, ft.Colors.BLACK12),
        ),
        border_radius=15,
        width=340,
    )

    # The Central Command (Classic Grey Theme)
    central_command = ft.Column(
        [
            ft.Icon(ft.Icons.ANALYTICS, size=100, color=ft.Colors.BLACK),
            ft.Text("Geo-Loan Engine", 
                    size=40, 
                    weight=ft.FontWeight.W_900, 
                    color=ft.Colors.BLACK
                    ),
            ft.Text("Risk Assessment & Spatial Analysis",
                    italic=True, 
                    size=18, 
                    color=ft.Colors.BLACK54
            ),
            ft.Divider(height=40, color=ft.Colors.TRANSPARENT),
            ft.ElevatedButton(
                "Generate Interactive Risk Map",
                icon=ft.Icons.MAP,
                on_click=launch_map_fn,
                height=60, width=350,
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.BLACK,
                    color=ft.Colors.WHITE,
                    shape=ft.RoundedRectangleBorder(radius=8),
                )
            ),
            ft.Container(height=10),
            ft.OutlinedButton(
                "Add New Loan Applicant",
                icon=ft.Icons.PERSON_ADD,
                on_click=add_borrower_fn,
                height=50, width=350,
                style=ft.ButtonStyle(
                    color=ft.Colors.BLACK,
                    side=ft.BorderSide(2, ft.Colors.BLACK),
                    shape=ft.RoundedRectangleBorder(radius=8),
                )
            ),
            ft.Container(height=20),
            status_text
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    # Main Layout Container
    layout =  ft.Container(
        # The Grey Theme Background
        bgcolor=ft.Colors.GREY_700,
        border_radius=30,
        padding=40,
        content=ft.Row(
            [
                ft.Container(expand=1), # Left spacer
                ft.Container(
                    content=central_command, 
                    expand=2, alignment=ft.alignment.Alignment(0, 0)),
                ft.Container(
                    content=side_panel, 
                    expand=1, 
                    alignment=ft.alignment.Alignment(0, 0),
                    padding=ft.padding.Padding(
                        left=0,
                        top=0,
                        right=0,
                        bottom=0,
                    )
                ), # Right table
            ],
            # This ensures that the table does not 
            # force the centre layout upwards vertically
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    )

    return layout, data_table

def build_table_rows(delete_fn):
    """Converts database records into interactive Flet DataRow objects."""

    df = get_loans_dataframe()
        
    rows = []
    if not df.empty:
        for _, row in df.tail(10).iloc[::-1].iterrows():
            rows.append(
                ft.DataRow(
                cells=[
                    ft.DataCell(
                        ft.Text(row['borrower_name'], 
                                size=11, 
                                color=ft.Colors.BLACK87
                        )
                    ),
                    ft.DataCell(
                        ft.Text(f"£{int(row['amount']):,}", 
                                size=11, 
                                color=ft.Colors.GREEN_700, 
                                weight=ft.FontWeight.BOLD,
                        )
                    ),
                    ft.DataCell(
                        ft.Text(str(row['outcode']).upper(), 
                                size=11, 
                                color=ft.Colors.BLACK54
                        )  
                    ),
                    ft.DataCell(
                        ft.IconButton(
                            icon=ft.Icons.DELETE,
                            icon_color=ft.Colors.RED_900,
                            icon_size=18,
                            tooltip="Remove Applicant",
                            on_click=lambda e, 
                            lid=row['id'], 
                            b_name=row['borrower_name']: delete_fn(lid, b_name)
                        )
                    ),
                ]
            )
        )
            
    return rows
        

    