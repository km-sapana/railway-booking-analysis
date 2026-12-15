"""Write the Excel MIS report and the charts."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

BLUE, INK, MUTED, GRID = "#2a78d6", "#1f2328", "#59636e", "#e4e7eb"
HEADER = PatternFill("solid", fgColor="1F3864")


def add_sheet(book, title, table, total_columns=()):
    sheet = book.create_sheet(title)
    headings = [name.replace("_", " ").replace("pct", "%") for name in table.columns]
    sheet.append([heading.capitalize() for heading in headings])
    for row in table.astype(object).where(table.notna(), None).values.tolist():
        sheet.append(row)
    last = sheet.max_row
    if total_columns:
        sheet.cell(last + 1, 1, "Total")
        for name in total_columns:
            column = table.columns.get_loc(name) + 1
            letter = get_column_letter(column)
            sheet.cell(last + 1, column, f"=SUM({letter}2:{letter}{last})")
        for cell in sheet[last + 1]:
            cell.font = Font(bold=True)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER
    for column, name in enumerate(table.columns, start=1):
        letter = get_column_letter(column)
        longest = max(len(str(cell.value or "")) for cell in sheet[letter][:last])
        sheet.column_dimensions[letter].width = max(longest + 4, 14)
        if name in ("revenue", "bookings", "rows"):
            for cell in sheet[letter][1:]:
                cell.number_format = "#,##0"
    sheet.freeze_panes = "A2"


def write_excel(path, tables):
    """tables: list of (sheet title, data, columns to total)."""
    book = Workbook()
    book.remove(book.active)
    for title, table, totals in tables:
        add_sheet(book, title, table, totals)
    book.save(path)


def new_chart(title, height=4):
    figure, axes = plt.subplots(figsize=(8, height), dpi=150)
    axes.set_title(title, loc="left", color=INK, fontsize=13, fontweight="bold", pad=14)
    axes.spines[["top", "right", "left", "bottom"]].set_visible(False)
    axes.tick_params(length=0, colors=MUTED)
    axes.set_axisbelow(True)
    return figure, axes


def save(figure, path):
    figure.text(0.99, 0.01, "Sample data, generated for this project", ha="right",
                color=MUTED, fontsize=8)
    figure.tight_layout(rect=(0, 0.03, 1, 1))
    figure.savefig(path)
    plt.close(figure)


def monthly_chart(table, path):
    figure, axes = new_chart("Revenue by travel month, 2025 (₹ lakh)")
    values = table["revenue"] / 100_000
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    axes.plot(months, values, color=BLUE, linewidth=2, marker="o", markersize=6)
    axes.set_ylim(0, values.max() * 1.18)
    axes.grid(axis="y", color=GRID)
    for spot in (values.idxmax(), values.idxmin()):
        axes.annotate(f"{values[spot]:.1f}", (spot, values[spot]), xytext=(0, 9),
                      textcoords="offset points", ha="center", color=INK)
    save(figure, path)


def route_chart(table, path):
    figure, axes = new_chart("Revenue by route (₹ lakh)", height=4.4)
    values = table["revenue"] / 100_000
    bars = axes.barh(table["route"], values, color=BLUE, height=0.6)
    axes.bar_label(bars, fmt="%.1f", padding=5, color=INK)
    axes.invert_yaxis()
    axes.set_xticks([])
    save(figure, path)


def cancellation_chart(table, path):
    figure, axes = new_chart("Bookings cancelled, by how early they were booked")
    bars = axes.bar(table["booked_ahead"], table["cancelled_pct"], color=BLUE, width=0.5)
    axes.bar_label(bars, fmt="%.1f%%", padding=4, color=INK)
    axes.set_yticks([])
    save(figure, path)
