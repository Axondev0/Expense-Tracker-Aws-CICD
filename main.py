import flet as ft
import datetime
import json
import os
from collections import defaultdict
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import csv

# Global variables
expenses = []
selected_month = "All"
months = ["All", "January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
DATA_FILE = "expenses.json"
BUDGET_FILE = "budget.json"
EMAIL_CONFIG_FILE = "email_config.json"
monthly_budget = 2000  # Default budget


def save_email_config(email, password):
    with open(EMAIL_CONFIG_FILE, "w") as f:
        json.dump({"email": email, "password": password}, f)


def load_email_config():
    if os.path.exists(EMAIL_CONFIG_FILE):
        with open(EMAIL_CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"email": "", "password": ""}


def save_budget():
    with open(BUDGET_FILE, "w") as f:
        json.dump({"budget": monthly_budget}, f)


def load_budget():
    global monthly_budget
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE, "r") as f:
            data = json.load(f)
            monthly_budget = data.get("budget", 2000)


def export_to_csv(month="All"):
    """Export expenses to CSV file"""
    filename = f"expenses_{month}_{datetime.date.today().strftime('%Y%m%d')}.csv"

    with open(filename, 'w', newline='') as csvfile:
        fieldnames = ['Date', 'Title', 'Category', 'Amount']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for exp in expenses:
            exp_month = exp["date"].strftime('%B')
            if month == "All" or exp_month == month:
                writer.writerow({
                    'Date': exp["date"].strftime('%Y-%m-%d'),
                    'Title': exp["title"],
                    'Category': exp["category"],
                    'Amount': f"${exp['amount']:.2f}"
                })

    return filename


def generate_email_report(month="All"):
    """Generate HTML email report"""

    # Filter expenses by month
    filtered_expenses = []
    total = 0
    category_totals = defaultdict(float)

    for exp in expenses:
        exp_month = exp["date"].strftime('%B')
        if month == "All" or exp_month == month:
            filtered_expenses.append(exp)
            total += exp["amount"]
            category_totals[exp["category"]] += exp["amount"]

    if not filtered_expenses:
        return None

    # Calculate budget status
    budget_percent = (total / monthly_budget) if monthly_budget > 0 else 0
    remaining = monthly_budget - total

    if budget_percent >= 1.0:
        status = " BUDGET EXCEEDED"
        status_color = "red"
    elif budget_percent >= 0.8:
        status = " WARNING - Approaching Limit"
        status_color = "orange"
    else:
        status = " ON TRACK"
        status_color = "green"

    # Create HTML report
    html = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
                h2 {{ color: #34495e; margin-top: 30px; }}
                .budget-status {{ padding: 15px; border-radius: 8px; background-color: {status_color}; color: white; font-size: 18px; font-weight: bold; text-align: center; margin: 20px 0; }}
                .summary {{ background: #ecf0f1; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                .summary-item {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #bdc3c7; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th {{ background-color: #3498db; color: white; padding: 12px; text-align: left; }}
                td {{ padding: 10px; border-bottom: 1px solid #ecf0f1; }}
                tr:hover {{ background-color: #f8f9fa; }}
                .category-bar {{ background: #3498db; height: 20px; border-radius: 5px; margin: 5px 0; }}
                .total {{ font-size: 24px; font-weight: bold; color: #2c3e50; text-align: right; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1> Expense Report for {month}</h1>
                <p>Generated on: {datetime.date.today().strftime('%B %d, %Y')}</p>

                <div class="budget-status">{status}</div>

                <div class="summary">
                    <h2> Summary</h2>
                    <div class="summary-item">
                        <span>Total Spending:</span>
                        <span><strong>${total:.2f}</strong></span>
                    </div>
                    <div class="summary-item">
                        <span>Monthly Budget:</span>
                        <span><strong>${monthly_budget:.2f}</strong></span>
                    </div>
                    <div class="summary-item">
                        <span>Remaining:</span>
                        <span style="color: {status_color};"><strong>${remaining:.2f}</strong></span>
                    </div>
                    <div class="summary-item">
                        <span>Budget Used:</span>
                        <span><strong>{budget_percent * 100:.1f}%</strong></span>
                    </div>
                </div>

                <h2> Spending by Category</h2>
                <table>
                    <tr>
                        <th>Category</th>
                        <th>Amount</th>
                        <th>% of Total</th>
                    </tr>
    """

    for cat, amt in category_totals.items():
        percentage = (amt / total) * 100
        html += f"""
                    <tr>
                        <td>{cat}</td>
                        <td>${amt:.2f}</td>
                        <td>{percentage:.1f}%</td>
                    </tr>
        """

    html += """
                </table>

                <h2> All Expenses</h2>
                <table>
                    <tr>
                        <th>Date</th>
                        <th>Title</th>
                        <th>Category</th>
                        <th>Amount</th>
                    </tr>
    """

    for exp in sorted(filtered_expenses, key=lambda x: x["date"], reverse=True):
        html += f"""
                    <tr>
                        <td>{exp['date'].strftime('%b %d, %Y')}</td>
                        <td>{exp['title']}</td>
                        <td>{exp['category']}</td>
                        <td>${exp['amount']:.2f}</td>
                    </tr>
        """

    html += f"""
                </table>

                <div class="total">
                    Total: ${total:.2f}
                </div>

                <p style="color: #7f8c8d; text-align: center; margin-top: 30px;">
                    Generated by Expense Tracker App
                </p>
            </div>
        </body>
    </html>
    """

    return html


def send_email_report(recipient_email, sender_email, sender_password, month="All"):
    """Send email report"""

    html_content = generate_email_report(month)

    if not html_content:
        return False, "No expenses found for the selected month"

    # Create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f' Expense Report - {month} - {datetime.date.today().strftime("%B %Y")}'
    msg['From'] = sender_email
    msg['To'] = recipient_email

    # Attach HTML
    html_part = MIMEText(html_content, 'html')
    msg.attach(html_part)

    try:
        # Send via Gmail SMTP
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return True, "Email sent successfully!"
    except Exception as e:
        return False, f"Failed to send email: {str(e)}"


def save_expenses():
    with open(DATA_FILE, "w") as f:
        json.dump([
            {
                "title": e["title"],
                "amount": e["amount"],
                "category": e["category"],
                "date": e["date"].strftime('%Y-%m-%d')
            } for e in expenses
        ], f)


def load_expenses():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            for item in data:
                expenses.append({
                    "title": item["title"],
                    "amount": item["amount"],
                    "category": item["category"],
                    "date": datetime.datetime.strptime(item["date"], '%Y-%m-%d').date()
                })


def main(page: ft.Page):
    page.title = " EXPENSE TRACKER"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    load_expenses()
    load_budget()

    email_config = load_email_config()

    # Theme toggle function
    def toggle_theme(e):
        if page.theme_mode == ft.ThemeMode.DARK:
            page.theme_mode = ft.ThemeMode.LIGHT
            theme_button.icon = ft.Icons.DARK_MODE
            theme_button.tooltip = "Switch to Dark Mode"
        else:
            page.theme_mode = ft.ThemeMode.DARK
            theme_button.icon = ft.Icons.LIGHT_MODE
            theme_button.tooltip = "Switch to Light Mode"
        page.update()

    # Theme toggle button
    theme_button = ft.IconButton(
        icon=ft.Icons.LIGHT_MODE,
        tooltip="Switch to Light Mode",
        on_click=toggle_theme,
        icon_size=30
    )

    # Title with theme button
    title_row = ft.Row([
        ft.Text(" Expense Tracker", size=32,
                weight=ft.FontWeight.BOLD, color=ft.Colors.CYAN),
        theme_button
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    # Budget input and settings (make it more prominent)
    budget_input = ft.TextField(
        label=" Set Monthly Budget",
        value=str(monthly_budget),
        width=200,
        keyboard_type="number",
        hint_text="Enter your budget"
    )

    def update_budget(e):
        global monthly_budget
        try:
            monthly_budget = float(budget_input.value)
            save_budget()
            refresh_ui()
            update_pie_chart()
            update_bar_chart()
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f" Budget updated to ${monthly_budget:.2f}"),
                bgcolor=ft.Colors.GREEN
            )
            page.snack_bar.open = True
            page.update()
            print(f" Budget updated to ${monthly_budget:.2f}")
        except ValueError:
            page.snack_bar = ft.SnackBar(
                content=ft.Text("❌ Invalid budget amount!"),
                bgcolor=ft.Colors.RED
            )
            page.snack_bar.open = True
            page.update()
            print("❌ Invalid budget amount!")

    budget_button = ft.ElevatedButton(
        "💾 Save Budget",
        on_click=update_budget,
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.GREEN,
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=10)
        ),
        height=50
    )

    budget_row = ft.Container(
        content=ft.Row([
            budget_input,
            budget_button
        ], spacing=10),
        padding=10,
        border=ft.border.all(2, ft.Colors.GREEN),
        border_radius=10,
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.GREEN)
    )

    dropdown = ft.Dropdown(
        label="Filter by Month",
        options=[ft.dropdown.Option(month) for month in months],
        value="All",
        on_change=lambda e: [refresh_ui(), update_pie_chart(), update_bar_chart()]
    )

    amount_input = ft.TextField(
        label="Amount", keyboard_type="number", width=120)
    title_input = ft.TextField(label="Title", width=160)
    category_input = ft.TextField(label="Category", width=140)

    # Date picker with on_change to capture selected date
    selected_date = {"value": None}

    def on_date_change(e):
        selected_date["value"] = date_picker.value
        print(f" Date selected: {selected_date['value']}")

    date_picker = ft.DatePicker(
        first_date=datetime.date(2023, 1, 1),
        last_date=datetime.date.today(),
        on_change=on_date_change
    )
    page.overlay.append(date_picker)

    pie_chart = ft.PieChart(
        sections=[],
        sections_space=2,
        center_space_radius=40,
        expand=True
    )

    # Bar Chart for category spending
    bar_chart = ft.BarChart(
        bar_groups=[],
        border=ft.border.all(1, ft.Colors.GREY_400),
        left_axis=ft.ChartAxis(
            labels_size=40,
        ),
        bottom_axis=ft.ChartAxis(
            labels_size=30,
        ),
        horizontal_grid_lines=ft.ChartGridLines(
            interval=50, color=ft.Colors.GREY_300, width=1
        ),
        tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.GREY_900),
        max_y=500,
        interactive=True,
        expand=True,
    )

    def update_pie_chart():
        month = dropdown.value
        category_totals = defaultdict(float)

        for exp in expenses:
            exp_month = exp["date"].strftime('%B')
            if month == "All" or exp_month == month:
                cat = exp["category"]
                amt = exp["amount"]
                category_totals[cat] += amt

        pie_chart.sections = [
            ft.PieChartSection(
                value=amt,
                title=f"{cat}\n${amt:.0f}",
                color=ft.Colors.CYAN if i % 2 == 0 else ft.Colors.TEAL
            )
            for i, (cat, amt) in enumerate(category_totals.items())
        ]

        pie_chart.update()

    def update_bar_chart():
        month = dropdown.value
        category_totals = defaultdict(float)

        for exp in expenses:
            exp_month = exp["date"].strftime('%B')
            if month == "All" or exp_month == month:
                cat = exp["category"]
                amt = exp["amount"]
                category_totals[cat] += amt

        # Update max_y based on data
        if category_totals:
            max_value = max(category_totals.values())
            bar_chart.max_y = max_value * 1.2  # 20% padding

        # Create bar groups
        bar_groups = []
        colors = [ft.Colors.BLUE, ft.Colors.GREEN, ft.Colors.ORANGE,
                  ft.Colors.PURPLE, ft.Colors.RED, ft.Colors.PINK]

        for i, (cat, amt) in enumerate(category_totals.items()):
            bar_groups.append(
                ft.BarChartGroup(
                    x=i,
                    bar_rods=[
                        ft.BarChartRod(
                            from_y=0,
                            to_y=amt,
                            width=40,
                            color=colors[i % len(colors)],
                            tooltip=f"{cat}\n${amt:.2f}",
                            border_radius=5,
                        ),
                    ],
                ),
            )

        bar_chart.bar_groups = bar_groups
        bar_chart.update()

    def add_expense(e):
        # Validate all fields are filled
        if not amount_input.value or not title_input.value or not category_input.value or not selected_date["value"]:
            print("❌ Error: Please fill all fields and pick a date!")
            return

        # Validate amount is a valid number
        try:
            amount = float(amount_input.value)
        except ValueError:
            print("❌ Error: Amount must be a valid number!")
            return

        # Add the expense
        expenses.append({
            "title": title_input.value,
            "amount": amount,
            "category": category_input.value,
            "date": selected_date["value"]
        })

        # Save to file
        save_expenses()

        # Clear input fields
        amount_input.value = ""
        title_input.value = ""
        category_input.value = ""
        selected_date["value"] = None

        # Update UI
        refresh_ui()
        update_pie_chart()
        update_bar_chart()
        page.update()

        print(" Expense added successfully!")

    def delete_expense(index):
        expenses.pop(index)
        save_expenses()
        refresh_ui()
        update_pie_chart()
        update_bar_chart()

    add_button = ft.ElevatedButton(
        "➕ Add",
        on_click=add_expense,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))
    )

    input_row = ft.ResponsiveRow([
        title_input,
        amount_input,
        category_input,
        ft.ElevatedButton(
            " Pick Date",
            on_click=lambda _: page.open(date_picker)
        ),
        add_button
    ], spacing=10, run_spacing=10)

    total_text = ft.Text(
        "",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.AMBER
    )

    budget_status_text = ft.Text(
        "",
        size=20,
        weight=ft.FontWeight.BOLD
    )

    budget_progress = ft.ProgressBar(
        value=0,
        bar_height=25,
        color=ft.Colors.GREEN,
        bgcolor=ft.Colors.GREY_800,
        border_radius=10
    )

    # Container for budget display
    budget_display = ft.Container(
        content=ft.Column([
            budget_status_text,
            budget_progress
        ], spacing=10),
        padding=15,
        border=ft.border.all(2, ft.Colors.AMBER),
        border_radius=10,
        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.AMBER)
    )

    expense_list = ft.Column()
    category_bars = ft.Column()

    # Email configuration dialog
    email_input = ft.TextField(
        label="Your Email",
        value=email_config.get("email", ""),
        width=300
    )
    password_input = ft.TextField(
        label="App Password",
        value=email_config.get("password", ""),
        password=True,
        can_reveal_password=True,
        width=300
    )

    def close_email_dialog(e):
        email_dialog.open = False
        page.update()

    def save_and_send_email(e):
        sender_email = email_input.value
        sender_password = password_input.value

        if not sender_email or not sender_password:
            page.snack_bar = ft.SnackBar(
                content=ft.Text("❌ Please enter email and password"),
                bgcolor=ft.Colors.RED
            )
            page.snack_bar.open = True
            page.update()
            return

        # Save config
        save_email_config(sender_email, sender_password)

        # Send email
        month = dropdown.value
        success, message = send_email_report(sender_email, sender_email, sender_password, month)

        if success:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f" {message}"),
                bgcolor=ft.Colors.GREEN
            )
            email_dialog.open = False
        else:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ {message}"),
                bgcolor=ft.Colors.RED
            )

        page.snack_bar.open = True
        page.update()

    email_dialog = ft.AlertDialog(
        title=ft.Text(" Email Configuration"),
        content=ft.Column([
            ft.Text("Enter your Gmail credentials:", size=14),
            ft.Text(" Use App Password, not regular password!",
                    size=12, color=ft.Colors.ORANGE),
            ft.Text("Get App Password: myaccount.google.com/apppasswords",
                    size=11, color=ft.Colors.BLUE),
            email_input,
            password_input,
        ], tight=True, spacing=10, height=300),
        actions=[
            ft.TextButton("Cancel", on_click=close_email_dialog),
            ft.ElevatedButton(" Send Report", on_click=save_and_send_email),
        ],
    )

    def open_email_dialog(e):
        page.dialog = email_dialog
        email_dialog.open = True
        page.update()

    def export_csv_clicked(e):
        month = dropdown.value
        try:
            filename = export_to_csv(month)
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f" Exported to {filename}"),
                bgcolor=ft.Colors.GREEN
            )
            page.snack_bar.open = True
            page.update()
            print(f" Exported to {filename}")
        except Exception as ex:
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Export failed: {str(ex)}"),
                bgcolor=ft.Colors.RED
            )
            page.snack_bar.open = True
            page.update()

    # Action buttons row
    action_buttons = ft.Row([
        ft.ElevatedButton(
            " Email Report",
            on_click=open_email_dialog,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=10)
            ),
            icon=ft.Icons.EMAIL
        ),
        ft.ElevatedButton(
            " Export to CSV",
            on_click=export_csv_clicked,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.PURPLE,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=10)
            ),
            icon=ft.Icons.DOWNLOAD
        ),
    ], spacing=10)

    def refresh_ui():
        month = dropdown.value
        filtered = []
        total = 0
        chart_data = defaultdict(float)

        for idx, exp in enumerate(expenses):
            exp_month = exp["date"].strftime('%B')
            if month == "All" or exp_month == month:
                filtered.append((idx, exp))
                total += exp["amount"]
                chart_data[exp["category"]] += exp["amount"]

        # Update budget status
        budget_percent = (total / monthly_budget) if monthly_budget > 0 else 0
        remaining = monthly_budget - total

        # Determine status and color
        if budget_percent >= 1.0:
            status = " EXCEEDED"
            status_color = ft.Colors.RED
            progress_color = ft.Colors.RED
        elif budget_percent >= 0.8:
            status = " WARNING"
            status_color = ft.Colors.ORANGE
            progress_color = ft.Colors.ORANGE
        else:
            status = " ON TRACK"
            status_color = ft.Colors.GREEN
            progress_color = ft.Colors.GREEN

        budget_status_text.value = f"Budget Status: {status} - ${remaining:.2f} remaining ({budget_percent * 100:.1f}%)"
        budget_status_text.color = status_color
        budget_progress.value = min(budget_percent, 1.0)
        budget_progress.color = progress_color

        # Update category bars
        category_bars.controls.clear()
        for cat, amount in chart_data.items():
            percent = (amount / total) if total else 0
            category_bars.controls.append(
                ft.Column([
                    ft.Text(f"{cat} - ${amount:.2f} ({percent * 100:.1f}%)"),
                    ft.ProgressBar(
                        value=percent, color=ft.Colors.LIGHT_BLUE_ACCENT)
                ])
            )

        # Update expense list
        expense_list.controls.clear()
        for idx, exp in filtered:
            card = ft.Card(
                ft.Container(
                    ft.Row([
                        ft.Column([
                            ft.Text(
                                exp["title"],
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE
                            ),
                            ft.Text(
                                f"${exp['amount']:.2f} | {exp['category']} | {exp['date'].strftime('%d %b %Y')}",
                                color=ft.Colors.GREY_400
                            )
                        ], spacing=5),
                        ft.IconButton(
                            ft.Icons.DELETE,
                            on_click=lambda e, i=idx: delete_expense(i),
                            icon_color=ft.Colors.RED_ACCENT
                        )
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    padding=15
                ),
                elevation=3,
                color=ft.Colors.with_opacity(0.1, ft.Colors.WHITE),
                shape=ft.RoundedRectangleBorder(radius=10)
            )
            expense_list.controls.append(card)

        # Update total with budget comparison
        total_text.value = f"📊 Total Spending for {month}: ${total:.2f} / ${monthly_budget:.2f}"

        # Add visual emphasis if over budget
        if budget_percent >= 1.0:
            total_text.color = ft.Colors.RED
        elif budget_percent >= 0.8:
            total_text.color = ft.Colors.ORANGE
        else:
            total_text.color = ft.Colors.GREEN

        page.update()

    # Charts side by side
    charts_row = ft.Row([
        ft.Container(
            content=ft.Column([
                ft.Text("📊 Pie Chart", size=20, weight=ft.FontWeight.BOLD),
                pie_chart
            ]),
            width=400,
            height=450,
            padding=10,
            border=ft.border.all(2, ft.Colors.CYAN),
            border_radius=10
        ),
        ft.Container(
            content=ft.Column([
                ft.Text("📊 Bar Chart", size=20, weight=ft.FontWeight.BOLD),
                bar_chart
            ]),
            width=500,
            height=450,
            padding=10,
            border=ft.border.all(2, ft.Colors.CYAN),
            border_radius=10
        ),
    ], spacing=20, scroll=ft.ScrollMode.AUTO)

    # Final layout
    page.add(
        ft.Column([
            title_row,
            ft.Divider(height=2, color=ft.Colors.CYAN),
            budget_row,
            ft.Divider(height=2, color=ft.Colors.CYAN),
            dropdown,
            input_row,
            action_buttons,
            ft.Divider(height=2, color=ft.Colors.AMBER),
            total_text,
            budget_display,
            ft.Divider(height=2, color=ft.Colors.CYAN),
            charts_row,
            ft.Divider(),
            category_bars,
            ft.Divider(),
            expense_list
        ], spacing=15)
    )

    refresh_ui()
    update_pie_chart()
    update_bar_chart()


ft.app(target=main)
