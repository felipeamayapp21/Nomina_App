import io
import json
import os
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

from modules.calculos import calcular_mes
import config


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

_STYLES = {
    "title": ParagraphStyle("title", fontSize=16, leading=20, spaceAfter=6,
                            textColor=colors.HexColor("#1a1d27"), fontName="Helvetica-Bold"),
    "subtitle": ParagraphStyle("subtitle", fontSize=10, leading=13, spaceAfter=4,
                               textColor=colors.HexColor("#475569"), fontName="Helvetica"),
    "section": ParagraphStyle("section", fontSize=11, leading=14, spaceBefore=10, spaceAfter=6,
                              textColor=colors.HexColor("#1a1d27"), fontName="Helvetica-Bold"),
    "body": ParagraphStyle("body", fontSize=8, leading=11, spaceAfter=2,
                           textColor=colors.HexColor("#1e293b"), fontName="Helvetica"),
    "value": ParagraphStyle("value", fontSize=8, leading=11, spaceAfter=2,
                            textColor=colors.HexColor("#1e293b"), fontName="Helvetica-Bold",
                            alignment=TA_RIGHT),
    "header_cell": ParagraphStyle("header_cell", fontSize=7, leading=9,
                                  textColor=colors.white, fontName="Helvetica-Bold",
                                  alignment=TA_CENTER),
    "cell": ParagraphStyle("cell", fontSize=7, leading=9,
                           textColor=colors.HexColor("#1e293b"), fontName="Helvetica",
                           alignment=TA_CENTER),
    "cell_left": ParagraphStyle("cell_left", fontSize=7, leading=9,
                                textColor=colors.HexColor("#1e293b"), fontName="Helvetica"),
    "cell_right": ParagraphStyle("cell_right", fontSize=7, leading=9,
                                 textColor=colors.HexColor("#1e293b"), fontName="Helvetica",
                                 alignment=TA_RIGHT),
    "total_label": ParagraphStyle("total_label", fontSize=8, leading=11,
                                  textColor=colors.HexColor("#1a1d27"), fontName="Helvetica-Bold"),
    "total_value": ParagraphStyle("total_value", fontSize=8, leading=11,
                                  textColor=colors.HexColor("#1a1d27"), fontName="Helvetica-Bold",
                                  alignment=TA_RIGHT),
    "footer": ParagraphStyle("footer", fontSize=6, leading=8,
                             textColor=colors.HexColor("#94a3b8"), fontName="Helvetica",
                             alignment=TA_CENTER),
}


def _load_employee(employee_id: str) -> dict:
    path = os.path.join(DATA_DIR, "employees", f"{employee_id}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"id": employee_id, "nombre": employee_id, "cedula": "", "cargo": ""}


def _color_fondo_hora(tipo: str):
    if tipo == "festivo":
        return colors.HexColor("#fef2f2")
    if tipo == "dominical":
        return colors.HexColor("#fff7ed")
    return None


def generar_pdf_mes(employee_id: str, year: int, month: int) -> bytes:
    emp = _load_employee(employee_id)
    resumen = calcular_mes(employee_id, year, month)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm)

    elements = []

    elements.append(Paragraph(f"Reporte Mensual de Nómina", _STYLES["title"]))
    elements.append(Paragraph(
        f"{emp.get('nombre', employee_id)} — {emp.get('cargo', '')} | "
        f"C.C. {emp.get('cedula', '')}",
        _STYLES["subtitle"]
    ))
    elements.append(Paragraph(
        f"Período: {year}-{month:02d}",
        _STYLES["subtitle"]
    ))
    elements.append(Spacer(1, 4 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    elements.append(Spacer(1, 4 * mm))

    resumen_data = [
        [Paragraph("Concepto", _STYLES["header_cell"]),
         Paragraph("Valor", _STYLES["header_cell"])],
        [Paragraph("Días laborados", _STYLES["cell_left"]),
         Paragraph(str(resumen["dias_laborados"]), _STYLES["cell_right"])],
        [Paragraph("Total horas", _STYLES["cell_left"]),
         Paragraph(str(resumen["total_horas"]), _STYLES["cell_right"])],
        [Paragraph("Horas diurnas", _STYLES["cell_left"]),
         Paragraph(str(resumen["horas_diurnas"]), _STYLES["cell_right"])],
        [Paragraph("Horas nocturnas", _STYLES["cell_left"]),
         Paragraph(str(resumen["horas_nocturnas"]), _STYLES["cell_right"])],
        [Paragraph("Salario base", _STYLES["cell_left"]),
         Paragraph(f"${resumen['salario_base']:,}", _STYLES["cell_right"])],
        [Paragraph("Pago por horas", _STYLES["cell_left"]),
         Paragraph(f"${resumen['total_bruto']:,.0f}", _STYLES["cell_right"])],
        [Paragraph("Auxilio de transporte", _STYLES["cell_left"]),
         Paragraph(f"${resumen['auxilio_transporte']:,}", _STYLES["cell_right"])],
        [Paragraph("Total devengado", _STYLES["total_label"]),
         Paragraph(f"${resumen['total_devengado']:,}", _STYLES["total_value"])],
        [Paragraph(f"Deducción salud ({resumen['porc_salud'] * 100:.1f}%)", _STYLES["cell_left"]),
         Paragraph(f"(${resumen['deduccion_salud']:,})", _STYLES["cell_right"])],
        [Paragraph(f"Deducción pensión ({resumen['porc_pension'] * 100:.1f}%)", _STYLES["cell_left"]),
         Paragraph(f"(${resumen['deduccion_pension']:,})", _STYLES["cell_right"])],
        [Paragraph("Total neto", _STYLES["total_label"]),
         Paragraph(f"${resumen['total_neto']:,}", _STYLES["total_value"])],
    ]
    t = Table(resumen_data, colWidths=[10 * cm, 5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1d27")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEABOVE", (0, -3), (-1, -3), 0.8, colors.HexColor("#1a1d27")),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 6 * mm))

    elements.append(Paragraph("Detalle de Jornadas", _STYLES["section"]))
    elements.append(Spacer(1, 2 * mm))

    header = [
        Paragraph("Fecha", _STYLES["header_cell"]),
        Paragraph("Tipo", _STYLES["header_cell"]),
        Paragraph("Horario", _STYLES["header_cell"]),
        Paragraph("H. Diurnas", _STYLES["header_cell"]),
        Paragraph("H. Nocturnas", _STYLES["header_cell"]),
        Paragraph("Pago", _STYLES["header_cell"]),
    ]
    rows = [header]

    for dia in resumen.get("detalle_dias", []):
        horarios = " / ".join(
            f'{b["inicio"]}-{b["fin"]}' for b in dia.get("bloques", [])
        )
        tipo = dia["tipo_dia"].capitalize()
        rows.append([
            Paragraph(dia["fecha"], _STYLES["cell"]),
            Paragraph(tipo, _STYLES["cell"]),
            Paragraph(horarios, _STYLES["cell_left"]),
            Paragraph(str(dia["horas_diurnas"]), _STYLES["cell"]),
            Paragraph(str(dia["horas_nocturnas"]), _STYLES["cell"]),
            Paragraph(f"${dia['pago_bruto']:,.0f}", _STYLES["cell_right"]),
        ])

    col_widths = [2.2 * cm, 1.8 * cm, 3.5 * cm, 2 * cm, 2 * cm, 2.5 * cm]
    t2 = Table(rows, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1d27")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e2e8f0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]
    for i, dia in enumerate(resumen.get("detalle_dias", []), start=1):
        cf = _color_fondo_hora(dia["tipo_dia"])
        if cf:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), cf))
    t2.setStyle(TableStyle(style_cmds))
    elements.append(t2)

    elements.append(Spacer(1, 8 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e1")))
    elements.append(Spacer(1, 4 * mm))
    elements.append(Paragraph(
        "Este es un documento informativo. Los valores son orientativos y "
        "deben ser contrastados con el desprendible de nómina oficial.",
        _STYLES["footer"]
    ))

    doc.build(elements)
    return buf.getvalue()


def generar_pdf_liquidacion(datos: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm)

    elements = []

    elements.append(Paragraph("Liquidación de Contrato de Trabajo", _STYLES["title"]))
    elements.append(Paragraph(
        f"{datos.get('nombre', '')} — {datos.get('cargo', '')}",
        _STYLES["subtitle"]
    ))
    elements.append(Spacer(1, 4 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    elements.append(Spacer(1, 4 * mm))

    info_rows = [
        [Paragraph("Fecha de ingreso:", _STYLES["total_label"]),
         Paragraph(datos.get("fecha_ingreso", ""), _STYLES["cell_left"])],
        [Paragraph("Fecha de retiro:", _STYLES["total_label"]),
         Paragraph(datos.get("fecha_retiro", ""), _STYLES["cell_left"])],
        [Paragraph("Tipo de retiro:", _STYLES["total_label"]),
         Paragraph(datos.get("tipo_retiro", ""), _STYLES["cell_left"])],
        [Paragraph("Salario base:", _STYLES["total_label"]),
         Paragraph(f"${datos.get('salario_base', 0):,}", _STYLES["cell_right"])],
        [Paragraph("Días trabajados:", _STYLES["total_label"]),
         Paragraph(str(datos.get('dias_totales', 0)), _STYLES["cell_right"])],
    ]
    t_info = Table(info_rows, colWidths=[5 * cm, 10 * cm])
    t_info.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    elements.append(t_info)
    elements.append(Spacer(1, 6 * mm))

    elements.append(Paragraph("Conceptos de Liquidación", _STYLES["section"]))
    elements.append(Spacer(1, 2 * mm))

    header = [
        Paragraph("Concepto", _STYLES["header_cell"]),
        Paragraph("Valor", _STYLES["header_cell"]),
    ]
    body = [header]

    concepts = [
        ("Salario pendiente", "salario_pendiente"),
        ("Prima de servicios", "prima"),
        ("Cesantías", "cesantias"),
        ("Intereses a las cesantías", "intereses_cesantias"),
        ("Vacaciones", "vacaciones"),
    ]
    for label, key in concepts:
        body.append([
            Paragraph(label, _STYLES["cell_left"]),
            Paragraph(f"${datos.get(key, 0):,}", _STYLES["cell_right"]),
        ])

    if datos.get("indemnizacion", 0) > 0:
        body.append([
            Paragraph("Indemnización", _STYLES["cell_left"]),
            Paragraph(f"${datos['indemnizacion']:,}", _STYLES["cell_right"]),
        ])

    body.append([
        Paragraph("Total bruto", _STYLES["total_label"]),
        Paragraph(f"${datos.get('total_bruto', 0):,}", _STYLES["total_value"]),
    ])
    if datos.get("deducciones", 0) > 0:
        body.append([
            Paragraph("Deducción salud (4%)", _STYLES["cell_left"]),
            Paragraph(f"(${datos.get('deduccion_salud', 0):,})", _STYLES["cell_right"]),
        ])
        body.append([
            Paragraph("Deducción pensión (4%)", _STYLES["cell_left"]),
            Paragraph(f"(${datos.get('deduccion_pension', 0):,})", _STYLES["cell_right"]),
        ])
        body.append([
            Paragraph("Total deducciones", _STYLES["cell_left"]),
            Paragraph(f"(${datos['deducciones']:,})", _STYLES["cell_right"]),
        ])
    body.append([
        Paragraph("Total neto a pagar", _STYLES["total_label"]),
        Paragraph(f"${datos.get('total_neto', 0):,}", _STYLES["total_value"]),
    ])

    t_conc = Table(body, colWidths=[10 * cm, 5 * cm])
    st = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1d27")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.HexColor("#f8fafc"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEABOVE", (0, -2), (-1, -2), 0.8, colors.HexColor("#1a1d27")),
    ]
    t_conc.setStyle(TableStyle(st))
    elements.append(t_conc)
    elements.append(Spacer(1, 6 * mm))

    elements.append(Paragraph(
        f"Fecha límite de pago: {datos.get('fecha_limite_pago', '')} "
        f"(15 días hábiles desde la fecha de retiro, según CST Art. 65)",
        _STYLES["body"]
    ))
    elements.append(Spacer(1, 4 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e1")))
    elements.append(Spacer(1, 4 * mm))
    elements.append(Paragraph(
        "Este documento es informativo. Los valores deben ser verificados "
        "contra la liquidación oficial emitida por la empresa.",
        _STYLES["footer"]
    ))

    doc.build(elements)
    return buf.getvalue()
