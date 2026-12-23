import json
import os
from flask import Blueprint, render_template, request, send_file
from flask_login import login_required
from modules.liquidacion import calcular_liquidacion, simular_fecha, generar_carta
from modules.pdf_generator import generar_pdf_liquidacion

liquidacion_bp = Blueprint("liquidacion", __name__, url_prefix="/liquidacion")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _cargar_empleados():
    path = os.path.join(DATA_DIR, "employees")
    os.makedirs(path, exist_ok=True)
    result = {}
    for fname in sorted(os.listdir(path)):
        if fname.endswith(".json"):
            with open(os.path.join(path, fname), "r", encoding="utf-8") as f:
                emp = json.load(f)
            result[emp["id"]] = emp
    return result


@liquidacion_bp.route("/", methods=["GET"])
@login_required
def formulario():
    return render_template("liquidacion/formulario.html", empleados=_cargar_empleados())


@liquidacion_bp.route("/calcular", methods=["POST"])
@login_required
def calcular():
    employee_id = request.form.get("employee_id", "")
    empleados = _cargar_empleados()
    emp = empleados.get(employee_id, {})

    datos = {
        "salario_base": int(request.form.get("salario_base", 0)),
        "fecha_ingreso": request.form.get("fecha_ingreso", ""),
        "fecha_retiro": request.form.get("fecha_retiro", ""),
        "tipo_retiro": request.form.get("tipo_retiro", "renuncia"),
        "nombre": emp.get("nombre", ""),
        "cargo": emp.get("cargo", ""),
        "cedula": emp.get("cedula", ""),
        "empresa": request.form.get("empresa", ""),
        "ciudad": request.form.get("ciudad", ""),
    }
    resultado = calcular_liquidacion(datos)
    return render_template("liquidacion/resultado.html", **resultado, datos=datos)


@liquidacion_bp.route("/pdf", methods=["POST"])
@login_required
def pdf():
    datos = {
        "salario_base": int(request.form.get("salario_base", 0)),
        "fecha_ingreso": request.form.get("fecha_ingreso", ""),
        "fecha_retiro": request.form.get("fecha_retiro", ""),
        "tipo_retiro": request.form.get("tipo_retiro", "renuncia"),
        "nombre": request.form.get("nombre", ""),
        "cargo": request.form.get("cargo", ""),
    }
    resultado = calcular_liquidacion(datos)
    datos.update(resultado)
    pdf_bytes = generar_pdf_liquidacion(datos)
    return send_file(
        __import__("io").BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="liquidacion.pdf",
    )


@liquidacion_bp.route("/carta", methods=["GET", "POST"])
@login_required
def carta():
    params = request.form if request.method == "POST" else request.args
    datos = {
        "nombre": params.get("nombre", ""),
        "cargo": params.get("cargo", ""),
        "cedula": params.get("cedula", ""),
        "empresa": params.get("empresa", ""),
        "ciudad": params.get("ciudad", ""),
        "fecha_ingreso": params.get("fecha_ingreso", ""),
        "fecha_retiro": params.get("fecha_retiro", ""),
    }
    carta_texto = generar_carta(datos)
    return render_template("liquidacion/carta.html", carta=carta_texto)


@liquidacion_bp.route("/simular", methods=["POST"])
@login_required
def simular():
    datos = {
        "salario_base": int(request.form.get("salario_base", 0)),
        "fecha_ingreso": request.form.get("fecha_ingreso", ""),
        "fecha_retiro": request.form.get("fecha_retiro", ""),
        "tipo_retiro": request.form.get("tipo_retiro", "renuncia"),
    }
    fecha_objetivo = request.form.get("fecha_objetivo", datos["fecha_retiro"])
    resultado_actual = calcular_liquidacion(datos)
    resultado_futuro = simular_fecha(datos, fecha_objetivo)
    return render_template(
        "liquidacion/simulacion.html",
        actual=resultado_actual,
        futuro=resultado_futuro,
        fecha_objetivo=fecha_objetivo,
    )
