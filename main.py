import datetime
import json
import os
from collections import defaultdict

import flet as ft

# Compatibility alias for color constants across Flet versions
try:
    COLORS = ft.colors  # Newer Flet
except AttributeError:  # pragma: no cover - fallback for older Flet
    COLORS = ft.Colors

# Keyboard type compatibility
try:  # Flet >= certain versions
    NUM_KB = ft.KeyboardType.NUMBER
except AttributeError:  # older Flet
    NUM_KB = "number"

def color_with_opacity(opacity: float, color: str) -> str:
    """Best-effort opacity helper across Flet versions.
    Falls back to the original color if not supported.
    """
    colors_mod = getattr(ft, "colors", None)
    if colors_mod is not None and hasattr(colors_mod, "with_opacity"):
        try:
            return colors_mod.with_opacity(opacity, color)
        except Exception:
            pass
    return color

# Persistent storage file (relative to project root)
DATA_FILE = "expenses.json"

# Month names for filtering
MONTHS = [
    "All",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

# In-memory store
expenses: list[dict] = []


def save_expenses() -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "title": e["title"],
                    "amount": e["amount"],
                    "category": e["category"],
                    "date": e["date"].strftime("%Y-%m-%d"),
                }
                for e in expenses
            ],
            f,
            ensure_ascii=False,
            indent=2,
        )


def load_expenses() -> None:
    if not os.path.exists(DATA_FILE):
        return
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for item in data:
            try:
                expenses.append(
                    {
                        "title": item["title"],
                        "amount": float(item["amount"]),
                        "category": item["category"],
                        "date": datetime.datetime.strptime(item["date"], "%Y-%m-%d").date(),
                    }
                )
            except Exception:
                # Skip malformed record
                continue
    except Exception:
        # Corrupt or unreadable file: ignore for now
        return


def main(page: ft.Page) -> None:
    page.title = " Expense Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    def show_snack(message: str, *, color: str = COLORS.WHITE, bgcolor: str | None = None) -> None:
        page.snack_bar = ft.SnackBar(content=ft.Text(message, color=color), bgcolor=bgcolor)
        page.snack_bar.open = True
        page.update()

    load_expenses()

    title = ft.Text(" Expense Tracker", size=32, weight=ft.FontWeight.BOLD, color=COLORS.CYAN)

    dropdown = ft.Dropdown(
        label="Filter by Month",
        options=[ft.dropdown.Option(month) for month in MONTHS],
        value="All",
    )

    amount_input = ft.TextField(label="Amount", keyboard_type=NUM_KB, width=140)
    title_input = ft.TextField(label="Title", width=200)
    category_input = ft.TextField(label="Category", width=160)

    date_picker = ft.DatePicker(first_date=datetime.date(2023, 1, 1), last_date=datetime.date.today())
    page.overlay.append(date_picker)

    pie_chart = ft.PieChart(sections=[], sections_space=2, center_space_radius=40, expand=True)

    total_text = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color=COLORS.AMBER)
    expense_list = ft.Column()
    category_bars = ft.Column()

    def update_pie_chart() -> None:
        month = dropdown.value
        category_totals: dict[str, float] = defaultdict(float)

        for exp in expenses:
            exp_month = exp["date"].strftime("%B")
            if month == "All" or exp_month == month:
                category_totals[exp["category"]] += float(exp["amount"])

        sections: list[ft.PieChartSection] = []
        colors_cycle = [COLORS.CYAN, COLORS.TEAL, COLORS.BLUE, COLORS.GREEN, COLORS.AMBER, COLORS.PINK]
        for i, (cat, amt) in enumerate(category_totals.items()):
            color = colors_cycle[i % len(colors_cycle)]
            sections.append(
                ft.PieChartSection(
                    value=max(amt, 0.0),
                    title=f"{cat}\n₹{amt:.2f}",
                    color=color,
                )
            )
        pie_chart.sections = sections
        pie_chart.update()

    def refresh_ui() -> None:
        month = dropdown.value
        filtered: list[tuple[int, dict]] = []
        total_amount = 0.0
        chart_data: dict[str, float] = defaultdict(float)

        for idx, exp in enumerate(expenses):
            exp_month = exp["date"].strftime("%B")
            if month == "All" or exp_month == month:
                filtered.append((idx, exp))
                total_amount += float(exp["amount"])
                chart_data[exp["category"]] += float(exp["amount"])

        # Update category bars
        category_bars.controls.clear()
        for cat, amount in chart_data.items():
            percent = (amount / total_amount) if total_amount else 0.0
            category_bars.controls.append(
                ft.Column(
                    [
                        ft.Text(f"{cat} - ₹{amount:.2f} ({percent * 100:.1f}%)"),
                        ft.ProgressBar(value=percent, color=COLORS.LIGHT_BLUE_ACCENT),
                    ]
                )
            )

        # Update expense cards
        expense_list.controls.clear()
        for idx, exp in filtered:
            card = ft.Card(
                ft.Container(
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(exp["title"], weight=ft.FontWeight.BOLD, color=COLORS.WHITE),
                                    ft.Text(
                                        f"₹{float(exp['amount']):.2f} | {exp['category']} | {exp['date'].strftime('%d %b %Y')}",
                                        color=COLORS.GREY_400,
                                    ),
                                ],
                                spacing=5,
                            ),
                            ft.IconButton(
                                ft.icons.DELETE,
                                on_click=lambda _e, i=idx: delete_expense(i),
                                icon_color=COLORS.RED_ACCENT,
                                tooltip="Delete",
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=15,
                ),
                elevation=3,
                color=color_with_opacity(0.1, COLORS.WHITE),
                shape=ft.RoundedRectangleBorder(radius=10),
            )
            expense_list.controls.append(card)

        total_text.value = f"Total for {month}: ₹{total_amount:.2f}"
        page.update()

    def clear_inputs() -> None:
        amount_input.value = ""
        title_input.value = ""
        category_input.value = ""
        date_picker.value = None

    def add_expense(_e) -> None:
        # Basic validation
        if not (amount_input.value and title_input.value and category_input.value and date_picker.value):
            show_snack("Please fill all fields and pick a date!", bgcolor=COLORS.RED_700)
            return
        try:
            amount_value = float(amount_input.value)
            if amount_value <= 0:
                show_snack("Amount must be greater than 0", bgcolor=COLORS.RED_700)
                return
        except ValueError:
            show_snack("Amount must be a valid number!", bgcolor=COLORS.RED_700)
            return

        expenses.append(
            {
                "title": title_input.value.strip(),
                "amount": amount_value,
                "category": category_input.value.strip(),
                "date": date_picker.value,
            }
        )

        save_expenses()
        clear_inputs()
        refresh_ui()
        update_pie_chart()
        show_snack("Expense added successfully!", bgcolor=COLORS.GREEN_700)

    def delete_expense(index: int) -> None:
        try:
            expenses.pop(index)
            save_expenses()
            refresh_ui()
            update_pie_chart()
            show_snack("Expense deleted", bgcolor=COLORS.BLUE_GREY_700)
        except IndexError:
            show_snack("Item not found", bgcolor=COLORS.RED_700)

    add_button = ft.ElevatedButton(
        "➕ Add",
        on_click=add_expense,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
    )

    input_row = ft.ResponsiveRow(
        [
            title_input,
            amount_input,
            category_input,
            ft.ElevatedButton("📅 Pick Date", on_click=lambda _: date_picker.pick_date()),
            add_button,
        ],
        spacing=10,
        run_spacing=10,
    )

    def on_month_change(_e) -> None:
        refresh_ui()
        update_pie_chart()

    dropdown.on_change = on_month_change

    # Layout
    page.add(
        ft.Column(
            [
                title,
                dropdown,
                input_row,
                total_text,
                ft.Container(content=pie_chart, width=420, height=420),
                ft.Divider(),
                category_bars,
                ft.Divider(),
                expense_list,
            ]
        )
    )

    # Initial UI state
    refresh_ui()
    update_pie_chart()


if __name__ == "__main__":
    ft.app(target=main)
