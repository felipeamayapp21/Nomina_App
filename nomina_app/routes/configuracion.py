import os
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from utils.storage import leer_json, escribir_json
from utils.auth import required_roles
import config
from modules.pais_config import listar_paises, set_pais_actual, get_pais_actual
import modules.pais_config
from modules.email_sender import enviar_pdf_nomina
from modules.pdf_generator import generar_pdf_mes
from datetime import date

config_bp = Blueprint("config", __name__, url_prefix="/config")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _validar_empleado(form):
    errores = []
    campos_num = {
        "salario_base": int,
        "auxilio_transporte": int,
        "deduccion_salud": float,
        "deduccion_pension": float,
        "horas_ordinarias_dia": float,
    }
    valores = {}
    for campo, tipo in campos_num.items():
        raw = form.get(campo, "0")
        try:
            valores[campo] = tipo(raw)
        except (ValueError, TypeError):
            errores.append(f"{campo} debe ser numérico")
            valores[campo] = 0

    if valores["salario_base"] < 0:
        errores.append("Salario base no puede ser negativo")
    if valores["auxilio_transporte"] < 0:
        errores.append("Auxilio de transporte no puede ser negativo")
    if not (0 <= valores["deduccion_salud"] <= 100):
        errores.append("Deducción salud debe estar entre 0% y 100%")
    if not (0 <= valores["deduccion_pension"] <= 100):
        errores.append("Deducción pensión debe estar entre 0% y 100%")

    # Convert % to decimal for storage
    valores["deduccion_salud"] = valores["deduccion_salud"] / 100
    valores["deduccion_pension"] = valores["deduccion_pension"] / 100

    return valores, errores


def _defaults_empleado():
    params = leer_json(os.path.join(DATA_DIR, "config", "parametros.json"))
    return {
        "auxilio_transporte": params.get("auxilio_transporte", config.AUXILIO_TRANSPORTE),
        "deduccion_salud": params.get("deduccion_salud", config.DEDUCCION_SALUD),
        "deduccion_pension": params.get("deduccion_pension", config.DEDUCCION_PENSION),
    }


@config_bp.route("/parametros", methods=["GET", "POST"])
@required_roles("admin")
def parametros():
    path = os.path.join(DATA_DIR, "config", "parametros.json")
    if request.method == "POST":
        params = {
            "smlmv": int(request.form["smlmv"]),
            "auxilio_transporte": int(request.form["auxilio_transporte"]),
            "divisor_horas_antes_julio": int(request.form["divisor_horas_antes_julio"]),
            "divisor_horas_desde_julio": int(request.form["divisor_horas_desde_julio"]),
            "fecha_cambio_jornada": request.form["fecha_cambio_jornada"],
            "hora_inicio_nocturno": int(request.form["hora_inicio_nocturno"]),
            "recargo_nocturno": float(request.form["recargo_nocturno"]),
            "recargo_dominical": float(request.form["recargo_dominical"]),
            "hora_extra_diurna": float(request.form["hora_extra_diurna"]),
            "hora_extra_nocturna": float(request.form["hora_extra_nocturna"]),
            "umbral_horas_extra_dia": int(request.form["umbral_horas_extra_dia"]),
            "deduccion_salud": float(request.form["deduccion_salud"]),
            "deduccion_pension": float(request.form["deduccion_pension"]),
            "smtp_host": request.form.get("smtp_host", ""),
            "smtp_port": int(request.form.get("smtp_port", 587)),
            "smtp_user": request.form.get("smtp_user", ""),
            "smtp_password": request.form.get("smtp_password", ""),
            "smtp_from": request.form.get("smtp_from", ""),
        }
        if not params["smtp_password"]:
            existing = leer_json(path)
            params["smtp_password"] = existing.get("smtp_password", "")
        escribir_json(path, params)
        flash("Parámetros actualizados", "success")
        return redirect(url_for("config.parametros"))
    params = leer_json(path)
    return render_template("configuracion/parametros.html", params=params)


@config_bp.route("/empleados", methods=["GET", "POST"])
@required_roles("admin", "empresario")
def empleados():
    emp_dir = os.path.join(DATA_DIR, "employees")
    os.makedirs(emp_dir, exist_ok=True)

    if request.method == "POST":
        valores, errores = _validar_empleado(request.form)
        if errores:
            for e in errores:
                flash(e, "error")
            defaults = _defaults_empleado()
            return render_template("configuracion/empleados.html",
                                   employees=_lista_empleados(),
                                   form=request.form,
                                   defaults=defaults), 400

        emp = {
            "id": request.form["id"],
            "nombre": request.form["nombre"],
            "cedula": request.form["cedula"],
            "correo": request.form.get("correo", ""),
            "cargo": request.form["cargo"],
            "fecha_ingreso": request.form["fecha_ingreso"],
            "tipo_contrato": request.form["tipo_contrato"],
            "salario_base": valores["salario_base"],
            "horas_ordinarias_dia": valores["horas_ordinarias_dia"],
            "dias_semana": int(request.form.get("dias_semana", 6)),
            "dia_descanso": int(request.form.get("dia_descanso", 6)),
            "tiene_auxilio_transporte": "tiene_auxilio_transporte" in request.form,
            "auxilio_transporte": valores["auxilio_transporte"],
            "deduccion_salud": valores["deduccion_salud"],
            "deduccion_pension": valores["deduccion_pension"],
        }
        escribir_json(os.path.join(emp_dir, f'{emp["id"]}.json'), emp)
        flash("Empleado guardado", "success")
        return redirect(url_for("config.empleados"))

    return render_template("configuracion/empleados.html",
                           employees=_lista_empleados(),
                           defaults=_defaults_empleado())


def _lista_empleados():
    emp_dir = os.path.join(DATA_DIR, "employees")
    os.makedirs(emp_dir, exist_ok=True)
    return [leer_json(os.path.join(emp_dir, f))
            for f in sorted(os.listdir(emp_dir))
            if f.endswith(".json")]


@config_bp.route("/empleados/<employee_id>/editar", methods=["GET", "POST"])
@required_roles("admin", "empresario")
def editar_empleado(employee_id):
    emp_dir = os.path.join(DATA_DIR, "employees")
    path = os.path.join(emp_dir, f"{employee_id}.json")
    emp = leer_json(path)
    if not emp:
        flash("Empleado no encontrado", "error")
        return redirect(url_for("config.empleados"))

    defaults = _defaults_empleado()

    if request.method == "POST":
        valores, errores = _validar_empleado(request.form)
        if errores:
            for e in errores:
                flash(e, "error")
            form = dict(request.form)
            form["id"] = employee_id
            return render_template("configuracion/empleados.html",
                                   employee=emp, form=form,
                                   employees=_lista_empleados(),
                                   defaults=defaults), 400

        emp.update({
            "nombre": request.form["nombre"],
            "cedula": request.form["cedula"],
            "correo": request.form.get("correo", ""),
            "cargo": request.form["cargo"],
            "fecha_ingreso": request.form["fecha_ingreso"],
            "tipo_contrato": request.form["tipo_contrato"],
            "salario_base": valores["salario_base"],
            "horas_ordinarias_dia": valores["horas_ordinarias_dia"],
            "dias_semana": int(request.form.get("dias_semana", 6)),
            "dia_descanso": int(request.form.get("dia_descanso", 6)),
            "tiene_auxilio_transporte": "tiene_auxilio_transporte" in request.form,
            "auxilio_transporte": valores["auxilio_transporte"],
            "deduccion_salud": valores["deduccion_salud"],
            "deduccion_pension": valores["deduccion_pension"],
        })
        escribir_json(path, emp)
        flash("Empleado actualizado", "success")
        return redirect(url_for("config.empleados"))

    return render_template("configuracion/empleados.html",
                           employee=emp,
                           employees=_lista_empleados(),
                           defaults=defaults)


@config_bp.route("/pais", methods=["GET", "POST"])
@required_roles("admin")
def pais():
    if request.method == "POST":
        codigo = request.form.get("pais", "CO")
        set_pais_actual(codigo)
        flash(f"País actualizado a {codigo}", "success")
        return redirect(url_for("config.pais"))
    pais_actual = get_pais_actual()
    paises = listar_paises()
    return render_template("configuracion/pais.html",
                           pais_actual=pais_actual,
                           paises=paises)


@config_bp.route("/probar-correo", methods=["POST"])
@login_required
def probar_correo():
    emp_path = os.path.join(DATA_DIR, "employees", f"{current_user.id}.json")
    empleado = {}
    if os.path.exists(emp_path):
        with open(emp_path, "r", encoding="utf-8") as f:
            empleado = json.load(f)
    else:
        empleado = {
            "id": current_user.id,
            "nombre": current_user.nombre,
            "correo": current_user.correo,
        }

    hoy = date.today().strftime("%Y-%m")
    try:
        year_int = int(hoy.split("-")[0])
        month_int = int(hoy.split("-")[1])
        pdf_bytes = generar_pdf_mes(current_user.id, year_int, month_int)
    except Exception:
        pdf_bytes = b"%PDF-1.4 test"

    resultado = enviar_pdf_nomina(empleado, hoy, pdf_bytes)
    return jsonify(resultado)


@config_bp.route("/pais/guardar", methods=["POST"])
@required_roles("admin")
def pais_guardar():
    codigo = request.form.get("codigo", "CO")
    path = os.path.join(modules.pais_config.PAISES_DIR, f"{codigo}.json")
    current = leer_json(path)
    if not current:
        flash("País no encontrado", "error")
        return redirect(url_for("config.pais"))

    campos_editables = [
        "smlmv", "auxilio_transporte", "divisor_horas_antes", "divisor_horas_desde",
        "hora_inicio_nocturno", "recargo_nocturno", "recargo_dominical_transitorio",
        "recargo_dominical_final", "hora_extra_diurna", "hora_extra_nocturna",
        "deduccion_salud", "deduccion_pension", "umbral_horas_extra_dia",
        "dia_descanso_default",
    ]
    for campo in campos_editables:
        val = request.form.get(campo)
        if val is not None:
            try:
                current[campo] = float(val) if "." in val else int(val)
            except (ValueError, TypeError):
                current[campo] = val

    current["nombre"] = request.form.get("nombre", current.get("nombre", codigo))
    current["ley_laboral"] = request.form.get("ley_laboral", current.get("ley_laboral", ""))

    escribir_json(path, current)
    flash("Parámetros de país actualizados", "success")
    return redirect(url_for("config.pais"))
