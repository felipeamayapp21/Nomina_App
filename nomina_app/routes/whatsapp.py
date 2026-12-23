"""Rutas para el parser de horarios desde WhatsApp."""
import json
import os
import re
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required
from modules.whatsapp_parser import extraer_turnos
from routes.jornada import guardar_jornada, jornada_ya_registrada
from utils.storage import listar_empleados
from utils.auth import get_filtered_employee_id
from utils.validators import es_employee_id_valido, es_fecha_valida

whatsapp_bp = Blueprint("whatsapp", __name__, url_prefix="/whatsapp")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

_HORA_VALIDA = re.compile(r"^\d{2}:\d{2}$")
_MAX_TURNOS = 200


def _empleado_existe(employee_id):
    return os.path.exists(os.path.join(DATA_DIR, "employees", f"{employee_id}.json"))


def _render(turnos, nombre, texto, empleados, employee_id="", seleccionadas=None):
    return render_template(
        "whatsapp/index.html",
        turnos=turnos,
        nombre=nombre,
        texto=texto,
        empleados=empleados,
        employee_id=employee_id,
        seleccionadas=seleccionadas or set(),
    )


@whatsapp_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    turnos = []
    nombre = ""
    texto = ""
    empleados = listar_empleados(DATA_DIR)
    employee_id = get_filtered_employee_id() or ""
    if not employee_id and len(empleados) == 1:
        employee_id = next(iter(empleados))
    if request.method == "POST":
        texto = request.form.get("texto_whatsapp", "")
        nombre = request.form.get("nombre_empleado", "")
        if texto and nombre:
            turnos = extraer_turnos(texto, nombre)
    return _render(turnos, nombre, texto, empleados, employee_id,
                   {t["fecha"] for t in turnos})


@whatsapp_bp.route("/registrar", methods=["POST"])
@login_required
def registrar():
    empleados = listar_empleados(DATA_DIR)
    employee_id = get_filtered_employee_id() or request.form.get("employee_id", "")
    nombre = request.form.get("nombre_empleado", "")
    texto = request.form.get("texto_whatsapp", "")

    if not es_employee_id_valido(employee_id):
        abort(400, description="Identificador de empleado invalido")
    if not _empleado_existe(employee_id):
        abort(400, description="El empleado seleccionado no existe")

    try:
        turnos = json.loads(request.form.get("turnos", "[]"))
    except (json.JSONDecodeError, TypeError):
        abort(400, description="Payload de turnos invalido")

    if not isinstance(turnos, list) or not turnos or len(turnos) > _MAX_TURNOS:
        abort(400, description="Payload de turnos invalido")

    seleccionadas = request.form.getlist("fecha_sel")
    if not seleccionadas:
        flash("Seleccioná al menos un día para registrarlo", "error")
        return _render(turnos, nombre, texto, empleados, employee_id,
                       {t["fecha"] for t in turnos})

    set_seleccionadas = set(seleccionadas)
    por_fecha = {}
    for t in turnos:
        if not isinstance(t, dict):
            abort(400, description="Payload de turnos invalido")
        fecha = t.get("fecha", "")
        bloques = t.get("bloques", [])
        if not es_fecha_valida(fecha) or not isinstance(bloques, list) or not bloques:
            abort(400, description="Turno con fecha u horarios invalidos")
        for b in bloques:
            if (not isinstance(b, dict) or not _HORA_VALIDA.match(str(b.get("inicio", "")))
                    or not _HORA_VALIDA.match(str(b.get("fin", "")))):
                abort(400, description="Horario invalido en los turnos")
        if fecha in set_seleccionadas:
            por_fecha[fecha] = bloques

    faltantes = set_seleccionadas - set(por_fecha)
    if faltantes:
        abort(400, description="Fechas seleccionadas sin turno asociado")

    conflictos = sorted(f for f in por_fecha if jornada_ya_registrada(employee_id, f))
    if conflictos:
        fechas_txt = ", ".join(conflictos)
        flash(
            f"{empleados.get(employee_id, employee_id)} ya tiene jornada registrada el "
            f"{fechas_txt}. No se registró nada: revisá el historial o hacé la "
            f"modificación desde Jornada > Historial y desmarcá ese día acá.",
            "error",
        )
        return _render(turnos, nombre, texto, empleados, employee_id,
                       set_seleccionadas)

    observaciones = request.form.get("observaciones", "")
    for fecha in sorted(por_fecha):
        guardar_jornada(employee_id, fecha, por_fecha[fecha], observaciones)

    meses = sorted({f[:7] for f in por_fecha})
    flash(f"{len(por_fecha)} turno(s) registrados correctamente", "success")
    if len(meses) > 1:
        flash(
            "Los turnos abarcan varios meses ("
            + ", ".join(meses)
            + f"): se muestra {meses[0]}, navegá al resto desde el historial.",
            "info",
        )
    return redirect(url_for("jornada.historial", employee_id=employee_id, mes=meses[0]))
