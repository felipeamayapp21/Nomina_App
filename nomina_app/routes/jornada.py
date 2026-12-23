import os
from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required
from modules.calculos import calcular_dia
from modules.festivos import es_domingo_o_festivo
from modules.pais_config import get_pais_actual
from utils.storage import leer_json, escribir_json, listar_empleados
from utils.auth import get_filtered_employee_id
from utils.validators import es_employee_id_valido, es_mes_valido, es_fecha_valida
import config

jornada_bp = Blueprint("jornada", __name__, url_prefix="/jornada")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _empleados():
    return listar_empleados(DATA_DIR)


def guardar_jornada(employee_id, fecha_str, bloques, observaciones=""):
    """Calcula y guarda la jornada de un día. Devuelve el registro escrito."""
    emp_path = os.path.join(DATA_DIR, "employees", f"{employee_id}.json")
    emp = leer_json(emp_path)
    salario = emp.get("salario_base", config.SMLMV)

    params = config.get_config()

    path = os.path.join(DATA_DIR, "jornadas", employee_id, f"{fecha_str[:7]}.json")
    data = leer_json(path)

    fecha_obj = date.fromisoformat(fecha_str)
    hora_ord = emp.get("horas_ordinarias_dia", 8)
    dia_descanso = emp.get("dia_descanso", 6)

    calc = calcular_dia(
        fecha_obj,
        bloques,
        salario,
        hora_ord,
        params.get("divisor_horas_antes_julio", config.DIVISOR_HORAS),
        params.get("divisor_horas_desde_julio", config.DIVISOR_HORAS_210),
        date.fromisoformat(params["fecha_cambio_jornada"]) if "fecha_cambio_jornada" in params else config.FECHA_CAMBIO_JORNADA,
        dia_descanso,
        get_pais_actual(),
    )

    es_df = es_domingo_o_festivo(fecha_obj, dia_descanso)

    registro = {
        "fecha": fecha_str,
        "tipo_dia": calc["tipo_dia"],
        "bloques": calc["bloques"],
        "horas_total": calc["horas_total"],
        "horas_diurnas": calc["horas_diurnas"],
        "horas_nocturnas": calc["horas_nocturnas"],
        "horas_dominicales_diurnas": calc["horas_diurnas"] if es_df else 0,
        "horas_dominicales_nocturnas": calc["horas_nocturnas"] if es_df else 0,
        "horas_extra": calc["horas_extra"],
        "pago_bruto": calc["pago_bruto"],
        "observaciones": observaciones,
    }

    data[fecha_str] = registro
    escribir_json(path, data)
    return registro


def jornada_ya_registrada(employee_id, fecha_str):
    path = os.path.join(DATA_DIR, "jornadas", employee_id, f"{fecha_str[:7]}.json")
    return fecha_str in leer_json(path)


@jornada_bp.route("/nueva", methods=["GET"])
@login_required
def nueva():
    return render_template("jornada/registro.html", empleados=_empleados())


@jornada_bp.route("/guardar", methods=["POST"])
@login_required
def guardar():
    employee_id = request.form.get("employee_id", "")
    fecha_str = request.form.get("fecha", "")
    if not es_employee_id_valido(employee_id) or not es_fecha_valida(fecha_str):
        abort(400, description="Identificador de empleado o fecha invalidos")
    bloques = []
    inicios = request.form.getlist("inicio[]")
    fines = request.form.getlist("fin[]")
    for i, f in zip(inicios, fines):
        if i and f:
            bloques.append({"inicio": i, "fin": f})

    guardar_jornada(employee_id, fecha_str, bloques, request.form.get("observaciones", ""))
    flash("Jornada registrada correctamente", "success")
    return redirect(url_for("jornada.historial", employee_id=employee_id, mes=fecha_str[:7]))


@jornada_bp.route("/historial", methods=["GET"])
@login_required
def historial():
    forced_id = get_filtered_employee_id()
    employee_id = forced_id or request.args.get("employee_id", "")
    mes = request.args.get("mes", date.today().strftime("%Y-%m"))
    if not es_mes_valido(mes):
        abort(400, description="Mes invalido")
    if employee_id and not es_employee_id_valido(employee_id):
        abort(400, description="Identificador de empleado invalido")
    path = os.path.join(DATA_DIR, "jornadas", employee_id, f"{mes}.json")
    data = leer_json(path) if employee_id else {}
    return render_template(
        "jornada/historial.html",
        empleados=_empleados(),
        employee_id=employee_id,
        mes=mes,
        jornadas=data,
    )


@jornada_bp.route("/editar/<fecha>", methods=["GET", "POST"])
@login_required
def editar(fecha):
    employee_id = request.args.get("employee_id", "")
    if not es_fecha_valida(fecha) or not es_employee_id_valido(employee_id):
        abort(400, description="Fecha o identificador de empleado invalidos")
    mes = fecha[:7]
    path = os.path.join(DATA_DIR, "jornadas", employee_id, f"{mes}.json")
    data = leer_json(path)

    if request.method == "POST":
        bloques = []
        inicios = request.form.getlist("inicio[]")
        fines = request.form.getlist("fin[]")
        for i, f in zip(inicios, fines):
            if i and f:
                bloques.append({"inicio": i, "fin": f})

        if fecha in data:
            guardar_jornada(employee_id, fecha, bloques, request.form.get("observaciones", ""))
        flash("Jornada actualizada", "success")
        return redirect(url_for("jornada.historial", employee_id=employee_id, mes=mes))

    return render_template(
        "jornada/registro.html",
        empleados=_empleados(),
        employee_id=employee_id,
        fecha=fecha,
        jornada=data.get(fecha, {}),
        editando=True,
    )


@jornada_bp.route("/eliminar/<fecha>", methods=["POST", "DELETE"])
@login_required
def eliminar(fecha):
    employee_id = request.form.get("employee_id", "")
    if not es_fecha_valida(fecha) or not es_employee_id_valido(employee_id):
        abort(400, description="Fecha o identificador de empleado invalidos")
    mes = fecha[:7]
    path = os.path.join(DATA_DIR, "jornadas", employee_id, f"{mes}.json")
    data = leer_json(path)
    data.pop(fecha, None)
    escribir_json(path, data)
    flash("Jornada eliminada", "success")
    return redirect(url_for("jornada.historial", employee_id=employee_id, mes=mes))
