"""Ruta de tracker de propinas."""
import os
from datetime import date
from flask import Blueprint, render_template, request, redirect, flash, jsonify, abort
from flask_login import login_required
from utils.storage import leer_json, escribir_json
from utils.validators import es_employee_id_valido, es_mes_valido, es_fecha_valida

propinas_bp = Blueprint("propinas", __name__, url_prefix="/propinas")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _empleados():
    path = os.path.join(DATA_DIR, "employees")
    os.makedirs(path, exist_ok=True)
    result = {}
    for fname in sorted(os.listdir(path)):
        if fname.endswith(".json"):
            emp = leer_json(os.path.join(path, fname))
            result[emp["id"]] = emp["nombre"]
    return result


def _propinas_path(employee_id, mes):
    return os.path.join(DATA_DIR, "propinas", employee_id, f"{mes}.json")


@propinas_bp.route("/", methods=["GET", "POST"])
@propinas_bp.route("/<mes>", methods=["GET", "POST"])
@login_required
def index(mes=None):
    if mes is None:
        mes = date.today().strftime("%Y-%m")
    if not es_mes_valido(mes):
        abort(400, description="Mes invalido")
    employee_id = request.args.get("employee_id", "")
    return render_template(
        "propinas/index.html",
        empleados=_empleados(),
        employee_id=employee_id,
        mes=mes,
    )


@propinas_bp.route("/api/<employee_id>/<mes>")
@login_required
def api(employee_id, mes):
    if not es_employee_id_valido(employee_id) or not es_mes_valido(mes):
        abort(400, description="Identificador de empleado o mes invalidos")
    data = leer_json(_propinas_path(employee_id, mes))
    return jsonify(data)


@propinas_bp.route("/guardar/<employee_id>/<mes>", methods=["POST"])
@login_required
def guardar(employee_id, mes):
    if not es_employee_id_valido(employee_id) or not es_mes_valido(mes):
        abort(400, description="Identificador de empleado o mes invalidos")
    path = _propinas_path(employee_id, mes)
    data = leer_json(path)

    fecha = request.form.get("fecha", "")
    monto_str = request.form.get("monto", "0")
    nota = request.form.get("nota", "")

    if not es_fecha_valida(fecha):
        flash("Debes seleccionar una fecha valida", "error")
        return redirect(f"/propinas/{mes}?employee_id={employee_id}")

    try:
        monto = int(float(monto_str))
    except (ValueError, TypeError):
        monto = 0

    if fecha not in data:
        data[fecha] = {"monto": 0, "nota": ""}

    data[fecha]["monto"] = data[fecha].get("monto", 0) + monto
    if nota:
        existing = data[fecha].get("nota", "")
        data[fecha]["nota"] = f"{existing}; {nota}" if existing else nota

    os.makedirs(os.path.dirname(path), exist_ok=True)
    escribir_json(path, data)
    flash("Propina registrada", "success")
    return redirect(f"/propinas/{mes}?employee_id={employee_id}")


@propinas_bp.route("/eliminar/<employee_id>/<mes>/<fecha>", methods=["POST"])
@login_required
def eliminar(employee_id, mes, fecha):
    if not es_employee_id_valido(employee_id) or not es_mes_valido(mes) or not es_fecha_valida(fecha):
        abort(400, description="Identificador de empleado, mes o fecha invalidos")
    path = _propinas_path(employee_id, mes)
    data = leer_json(path)
    data.pop(fecha, None)
    escribir_json(path, data)
    flash("Propina eliminada", "success")
    return redirect(f"/propinas/{mes}?employee_id={employee_id}")
