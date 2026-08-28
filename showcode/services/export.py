from __future__ import annotations

from pathlib import Path

from showcode.db import Show, format_duration
from showcode.services.shows import total_duration

_HEADERS = ["#", "Atleta/Grupo", "Música", "Artista", "Início", "Fim", "Fade in", "Fade out", "Duração", "Obs."]


def _rows(show: Show) -> list[list[str]]:
    rows = []
    for item in show.items:
        rows.append(
            [
                str(item.position + 1),
                item.performer,
                item.music.title,
                item.music.artist,
                format_duration(item.cue_start) if item.cue_start else "-",
                format_duration(item.cue_end) if item.cue_end else "-",
                f"{item.fade_in:g}s" if item.fade_in else "-",
                f"{item.fade_out:g}s" if item.fade_out else "-",
                format_duration(item.effective_duration),
                item.notes,
            ]
        )
    return rows


def export_show_pdf(show: Show, output_path: str | Path) -> Path:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet

    output_path = Path(output_path)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=landscape(A4),
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    subtitle_parts = []
    if show.show_date:
        subtitle_parts.append(show.show_date.strftime("%d/%m/%Y"))
    if show.location:
        subtitle_parts.append(show.location)
    subtitle_parts.append(f"Duração total: {format_duration(total_duration(show))}")

    elements = [
        Paragraph(show.name, styles["Title"]),
        Paragraph(" — ".join(subtitle_parts), styles["Normal"]),
        Spacer(1, 6 * mm),
    ]

    table = Table([_HEADERS] + _rows(show), repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    return output_path


def export_show_xlsx(show: Show, output_path: str | Path) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    output_path = Path(output_path)
    wb = Workbook()
    ws = wb.active
    ws.title = "Ordem do show"

    ws.append([show.name])
    ws["A1"].font = Font(bold=True, size=14)
    info = []
    if show.show_date:
        info.append(show.show_date.strftime("%d/%m/%Y"))
    if show.location:
        info.append(show.location)
    info.append(f"Duração total: {format_duration(total_duration(show))}")
    ws.append([" — ".join(info)])
    ws.append([])

    header_fill = PatternFill("solid", fgColor="2C3E50")
    header_font = Font(bold=True, color="FFFFFF")
    ws.append(_HEADERS)
    for cell in ws[ws.max_row]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row in _rows(show):
        ws.append(row)

    widths = [5, 25, 30, 25, 8, 8, 9, 9, 10, 30]
    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + index)].width = width

    wb.save(output_path)
    return output_path
