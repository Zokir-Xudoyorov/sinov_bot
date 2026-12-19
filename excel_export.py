from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from database import calculate_currency_totals


def _style_header(ws, headers: list[str]) -> None:
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")


def _auto_fit_columns(ws) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val = str(cell.value or "")
            if len(val) > max_len:
                max_len = len(val)
        ws.column_dimensions[col_letter].width = min(max_len + 4, 35)


def build_user_excel(rows, full_name: str, period_label: str) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Hisobot"

    headers = [
        "№",
        "Sana va vaqt",
        "Valyuta",
        "Yo'nalish",
        "Kiritilgan summa",
        "Natija summa",
        "Kurs (so'm)",
    ]
    _style_header(ws, headers)

    for idx, (curr, direction, inp, out, rate, created_at) in enumerate(rows, start=1):
        ws.append([idx, created_at, curr, direction, round(inp, 2), round(out, 2), round(rate, 2)])
        for c in (5, 6, 7):
            ws.cell(row=idx + 1, column=c).number_format = "#,##0.00"

    # Umumiy statistika varag'i
    ws_stat = wb.create_sheet("Umumiy statistika")
    ws_stat.append(["Foydalanuvchi:", full_name])
    ws_stat.append(["Davr:", period_label])
    ws_stat.append(["Jami amallar soni:", len(rows)])
    ws_stat.append([])

    stat_start = 5
    stat_headers = ["Valyuta", "Sotib olingan (UZS->Val)", "Sotilgan (Val->UZS)", "Jami aylanma"]
    ws_stat.append(stat_headers)
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    for c in range(1, 5):
        cell = ws_stat.cell(row=stat_start, column=c)
        cell.fill = header_fill
        cell.font = header_font

    totals = calculate_currency_totals(rows)
    for row_offset, curr in enumerate(("USD", "EUR", "RUB"), start=1):
        t = totals[curr]
        ws_stat.append([curr, round(t["bought"], 2), round(t["sold"], 2), round(t["total"], 2)])
        for c in (2, 3, 4):
            ws_stat.cell(row=stat_start + row_offset, column=c).number_format = "#,##0.00"

    _auto_fit_columns(ws)
    _auto_fit_columns(ws_stat)

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def build_admin_excel(rows) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Barcha ayirboshlashlar"

    headers = [
        "№",
        "Sana va vaqt",
        "Foydalanuvchi",
        "Telefon",
        "Valyuta",
        "Yo'nalish",
        "Kiritilgan summa",
        "Natija summa",
        "Kurs (so'm)",
    ]
    _style_header(ws, headers)

    for idx, (curr, direction, inp, out, rate, created_at, full_name, phone) in enumerate(
        rows, start=1
    ):
        ws.append([
            idx,
            created_at,
            full_name or "Noma'lum",
            phone or "-",
            curr,
            direction,
            round(inp, 2),
            round(out, 2),
            round(rate, 2),
        ])
        for c in (7, 8, 9):
            ws.cell(row=idx + 1, column=c).number_format = "#,##0.00"

    _auto_fit_columns(ws)

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()