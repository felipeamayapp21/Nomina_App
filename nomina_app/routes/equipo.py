"""Ruta de modo equipo — vista supervisor multi-empleado."""
import csv
import io
import os
from datetime import date
from flask import Blueprint, render_template, jsonify, send_file, Response, abort
from flask_login import login_required
from modules.calculos import calcular_mes
from modules.pdf_generator import generar_pdf_mes
from modules.pais_config import get_pais_actual
from utils.storage import leer_json
from utils.auth import required_roles
from utils.validators import es_employee_id_valido, es_mes_valido

equipo_bp = Blueprint("equipo", __name__, url_prefix="/equipo")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _empleados():
    path = os.path.join(DATA_DIR, "employees")
    os.makedirs(path, exist_ok=True)
    result = []
    for fname in sorted(os.listdir(path)):
        if fname.endswith(".json"):
            emp = leer_json(os.path.join(path, fname))
            result.append(emp)
    return result


@equipo_bp.route("/")
@required_roles("admin", "empresario")
def index():
    employees = _empleados()
    return render_template("equipo/index.html", empleados=employees)


@equipo_bp.route("/api/<mes>")
@required_roles("admin", "empresario")
def api(mes):
    if not es_mes_valido(mes):
        abort(400, description="Mes invalido")
    year, month = map(int, mes.split("-"))
    employees = _empleados()
    data = {}
    for emp in employees:
        eid = emp["id"]
        resumen = calcular_mes(eid, year, month, pais_config=get_pais_actual())
        resumen["nombre"] = emp.get("nombre", eid)
        resumen["dias_semana"] = emp.get("dias_semana", 6)
        data[eid] = resumen
    return jsonify(data)


@equipo_bp.route("/pdf/<employee_id>/<mes>")
@required_roles("admin", "empresario")
def pdf(employee_id, mes):
    if not es_employee_id_valido(employee_id) or not es_mes_valido(mes):
        abort(400, description="Identificador de empleado o mes invalidos")
    year, month = map(int, mes.split("-"))
    pdf_bytes = generar_pdf_mes(employee_id, year, month)
    return send_file(
        __import__("io").BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"nomina_{employee_id}_{mes}.pdf",
    )


@equipo_bp.route("/csv/<mes>")
@required_roles("admin", "empresario")
def csv_equipo(mes):
    if not es_mes_valido(mes):
        abort(400, description="Mes invalido")
    year, month = map(int, mes.split("-"))
    employees = _empleados()
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "id", "nombre", "dias_laborados", "horas_total", "horas_extra",
        "dias_dominicales", "dias_festivos", "total_bruto",
        "total_deducciones", "total_neto",
    ])
    writer.writeheader()
    for emp in employees:
        resumen = calcular_mes(emp["id"], year, month, pais_config=get_pais_actual())
        writer.writerow({
            "id": emp["id"],
            "nombre": emp.get("nombre", ""),
            "dias_laborados": resumen["dias_laborados"],
            "horas_total": resumen["total_horas"],
            "horas_extra": resumen["horas_extra"],
            "dias_dominicales": resumen["dias_dominicales"],
            "dias_festivos": resumen["dias_festivos"],
            "total_bruto": resumen["total_bruto"],
            "total_deducciones": resumen["total_deducciones"],
            "total_neto": resumen["total_neto"],
        })
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f'attachment; filename="equipo_{mes}.csv"'},
    )
