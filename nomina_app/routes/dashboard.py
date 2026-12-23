import csv
import io
import json
import os
from datetime import date
from flask import Blueprint, render_template, jsonify, send_file, request, flash, Response, abort
from flask_login import login_required
from modules.calculos import calcular_mes, calcular_quincenas
from modules.pdf_generator import generar_pdf_mes
from modules.email_sender import enviar_pdf_nomina
from modules.alertas import calcular_alertas
from modules.pais_config import get_pais_actual
from utils.validators import es_employee_id_valido, es_mes_valido

MESES_NOMBRE = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
    7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _empleados():
    path = os.path.join(DATA_DIR, "employees")
    os.makedirs(path, exist_ok=True)
    result = {}
    for fname in sorted(os.listdir(path)):
        if fname.endswith(".json"):
            with open(os.path.join(path, fname), "r", encoding="utf-8") as f:
                emp = json.load(f)
            result[emp["id"]] = emp["nombre"]
    return result


def _meses_con_datos(employee_id):
    path = os.path.join(DATA_DIR, "jornadas", employee_id)
    if not os.path.isdir(path):
        return []
    return sorted(
        f[:-5] for f in os.listdir(path)
        if f.endswith(".json") and es_mes_valido(f[:-5])
    )


@dashboard_bp.route("/")
@dashboard_bp.route("/<mes>")
@login_required
def index(mes=None):
    if mes is None:
        mes = request.args.get("mes") or date.today().strftime("%Y-%m")
    if not es_mes_valido(mes):
        abort(400, description="Mes invalido")
    empleados = _empleados()
    employee_id = request.args.get("employee_id", "")
    if employee_id and (not es_employee_id_valido(employee_id)
                        or employee_id not in empleados):
        abort(400, description="Identificador de empleado invalido")
    if not employee_id and len(empleados) == 1:
        employee_id = next(iter(empleados))
    alertas = calcular_alertas(date.today(), date.today())[:3]
    meses_con_datos = {eid: _meses_con_datos(eid) for eid in empleados}
    return render_template(
        "dashboard/index.html",
        empleados=empleados,
        mes=mes,
        employee_id=employee_id,
        meses_con_datos=meses_con_datos,
        alertas=alertas,
    )


@dashboard_bp.route("/api/<mes>")
@dashboard_bp.route("/api/<employee_id>/<mes>")
@login_required
def api(employee_id=None, mes=None):
    if mes is None:
        mes = date.today().strftime("%Y-%m")
    if not es_mes_valido(mes) or (employee_id and not es_employee_id_valido(employee_id)):
        abort(400, description="Mes o identificador de empleado invalidos")
    year, month = map(int, mes.split("-"))
    emp_id = employee_id or ""

    empleados_lista = list(_empleados().keys())
    data = {}
    for eid in ([emp_id] if emp_id else empleados_lista):
        resumen = calcular_mes(eid, year, month, pais_config=get_pais_actual())
        data[eid] = resumen

    return jsonify(data)


@dashboard_bp.route("/api/<employee_id>/<mes>/quincenas")
@login_required
def api_quincenas(employee_id, mes):
    if not es_employee_id_valido(employee_id) or not es_mes_valido(mes):
        abort(400, description="Mes o identificador de empleado invalidos")
    year, month = map(int, mes.split("-"))
    data = calcular_quincenas(employee_id, year, month, pais_config=get_pais_actual())
    return jsonify(data)


@dashboard_bp.route("/pdf/<mes>")
@dashboard_bp.route("/pdf/<employee_id>/<mes>")
@login_required
def pdf(employee_id=None, mes=None):
    if mes is None:
        mes = date.today().strftime("%Y-%m")
    if not es_mes_valido(mes) or (employee_id and not es_employee_id_valido(employee_id)):
        abort(400, description="Mes o identificador de empleado invalidos")
    year, month = map(int, mes.split("-"))
    emp_id = employee_id or ""

    pdf_bytes = generar_pdf_mes(emp_id, year, month)
    return send_file(
        __import__("io").BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"nomina_{emp_id}_{mes}.pdf",
    )


@dashboard_bp.route("/enviar-correo/<employee_id>/<mes>", methods=["POST"])
@login_required
def enviar_correo(employee_id, mes):
    if not es_employee_id_valido(employee_id) or not es_mes_valido(mes):
        abort(400, description="Mes o identificador de empleado invalidos")
    year, month = map(int, mes.split("-"))
    pdf_bytes = generar_pdf_mes(employee_id, year, month)

    emp_path = os.path.join(DATA_DIR, "employees", f"{employee_id}.json")
    empleado = {}
    if os.path.exists(emp_path):
        with open(emp_path, "r", encoding="utf-8") as f:
            empleado = json.load(f)

    resultado = enviar_pdf_nomina(empleado, mes, pdf_bytes)
    return jsonify(resultado)


@dashboard_bp.route("/csv/<mes>")
@dashboard_bp.route("/csv/<employee_id>/<mes>")
@login_required
def exportar_csv(employee_id=None, mes=None):
    if mes is None:
        mes = date.today().strftime("%Y-%m")
    if not es_mes_valido(mes) or (employee_id and not es_employee_id_valido(employee_id)):
        abort(400, description="Mes o identificador de empleado invalidos")
    year, month = map(int, mes.split("-"))
    emp_id = employee_id or ""

    resumen = calcular_mes(emp_id, year, month, pais_config=get_pais_actual())
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "fecha", "tipo_dia", "horas_total", "horas_diurnas",
        "horas_nocturnas", "horas_ordinarias", "horas_extra",
        "pago_bruto",
    ])
    writer.writeheader()
    for dia in resumen["detalle_dias"]:
        writer.writerow({
            "fecha": dia["fecha"],
            "tipo_dia": dia["tipo_dia"],
            "horas_total": dia["horas_total"],
            "horas_diurnas": dia["horas_diurnas"],
            "horas_nocturnas": dia["horas_nocturnas"],
            "horas_ordinarias": dia["horas_ordinarias"],
            "horas_extra": dia["horas_extra"],
            "pago_bruto": dia["pago_bruto"],
        })
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f'attachment; filename="nomina_{emp_id}_{mes}.csv"'},
    )


@dashboard_bp.route("/comparar/<mes>", methods=["GET", "POST"])
@dashboard_bp.route("/comparar/<employee_id>/<mes>", methods=["GET", "POST"])
@login_required
def comparar(employee_id=None, mes=None):
    if mes is None:
        mes = date.today().strftime("%Y-%m")
    if not es_mes_valido(mes) or (employee_id and not es_employee_id_valido(employee_id)):
        abort(400, description="Mes o identificador de empleado invalidos")
    year, month = int(mes.split("-")[0]), int(mes.split("-")[1])
    emp_id = employee_id or ""

    quincenas_data = calcular_quincenas(emp_id, year, month, pais_config=get_pais_actual())
    qs = quincenas_data["quincenas"]
    q1 = qs[0]
    q2 = qs[1]

    def _leer_monto(campo):
        raw = request.form.get(campo, "")
        if raw is None or str(raw).strip() == "":
            return None
        try:
            return float(raw)
        except (ValueError, TypeError):
            return None

    pagado_q1 = pagado_q2 = None
    if request.method == "POST":
        pagado_q1 = _leer_monto("pagado_q1")
        pagado_q2 = _leer_monto("pagado_q2")

    dif_q1 = (q1["total_neto"] - pagado_q1) if pagado_q1 is not None else None
    dif_q2 = (q2["total_neto"] - pagado_q2) if pagado_q2 is not None else None

    total_calculado = q1["total_neto"] + q2["total_neto"]
    total_pagado = None
    diferencia = None
    solo_q1 = pagado_q1 is not None and pagado_q2 is None
    solo_q2 = pagado_q1 is None and pagado_q2 is not None
    if pagado_q1 is not None and pagado_q2 is not None:
        total_pagado = pagado_q1 + pagado_q2
        diferencia = total_calculado - total_pagado

    return render_template(
        "dashboard/comparador.html",
        q1=q1,
        q2=q2,
        total_calculado=total_calculado,
        pagado_q1=pagado_q1,
        pagado_q2=pagado_q2,
        dif_q1=dif_q1,
        dif_q2=dif_q2,
        solo_q1=solo_q1,
        solo_q2=solo_q2,
        total_pagado=total_pagado,
        diferencia=diferencia,
        mes=mes,
        employee_id=emp_id,
        meses_nombre=MESES_NOMBRE,
    )
