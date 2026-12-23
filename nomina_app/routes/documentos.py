import html
import io
from flask import Blueprint, render_template, request, send_file, flash, redirect, url_for
from flask_login import login_required
from modules.documentos import (
    obtener_categorias_resumen, obtener_categoria, obtener_documento,
    listar_plantillas, obtener_plantilla, renderizar_plantilla,
    generar_pdf_plantilla,
)

documentos_bp = Blueprint("documentos", __name__, url_prefix="/documentos")


@documentos_bp.route("/")
@login_required
def index():
    categorias = obtener_categorias_resumen()
    return render_template("documentos/index.html", categorias=categorias)


@documentos_bp.route("/categoria/<slug>")
@login_required
def categoria(slug):
    cat = obtener_categoria(slug)
    if not cat:
        flash("Categoria no encontrada", "error")
        return redirect(url_for("documentos.index"))
    return render_template("documentos/categoria.html", categoria=cat)


@documentos_bp.route("/calendario")
@login_required
def calendario():
    cat = obtener_categoria("calendario-de-prestaciones")
    return render_template("documentos/detalle.html",
                           tipo_contenido="calendario",
                           categoria=cat)


@documentos_bp.route("/derechos")
@login_required
def derechos():
    cat = obtener_categoria("tus-derechos")
    return render_template("documentos/detalle.html",
                           tipo_contenido="derechos",
                           categoria=cat)


@documentos_bp.route("/entes")
@login_required
def entes():
    cat = obtener_categoria("a-quien-acudir")
    return render_template("documentos/detalle.html",
                           tipo_contenido="entes",
                           categoria=cat)


@documentos_bp.route("/<slug_cat>/<slug_doc>")
@login_required
def detalle(slug_cat, slug_doc):
    cat = obtener_categoria(slug_cat)
    if not cat:
        flash("Categoria no encontrada", "error")
        return redirect(url_for("documentos.index"))

    if slug_cat == "tus-derechos":
        for item in cat.get("elementos", []):
            if item.get("slug") == slug_doc:
                return render_template("documentos/detalle.html",
                                       tipo_contenido="derecho",
                                       item=item, categoria=cat)
        flash("Derecho no encontrado", "error")
        return redirect(url_for("documentos.derechos"))

    if slug_cat == "calendario-de-prestaciones":
        return redirect(url_for("documentos.calendario"))

    if slug_cat == "a-quien-acudir":
        return redirect(url_for("documentos.entes"))

    if slug_cat == "plantillas-descargables":
        return redirect(url_for("documentos.ver_plantilla", slug=slug_doc))

    item = obtener_documento(slug_cat, slug_doc)
    if not item:
        flash("Documento no encontrado", "error")
        return redirect(url_for("documentos.categoria", slug=slug_cat))

    return render_template("documentos/detalle.html",
                           tipo_contenido="documento",
                           item=item, categoria=cat)


@documentos_bp.route("/plantillas")
@login_required
def plantillas():
    items = listar_plantillas()
    return render_template("documentos/plantillas.html", plantillas=items)


@documentos_bp.route("/plantilla/<slug>")
@login_required
def ver_plantilla(slug):
    plantilla = obtener_plantilla(slug)
    if not plantilla:
        flash("Plantilla no encontrada", "error")
        return redirect(url_for("documentos.plantillas"))
    return render_template("documentos/plantilla.html", plantilla=plantilla)


@documentos_bp.route("/plantilla/<slug>/generar", methods=["POST"])
@login_required
def generar_plantilla_pdf(slug):
    plantilla = obtener_plantilla(slug)
    if not plantilla:
        flash("Plantilla no encontrada", "error")
        return redirect(url_for("documentos.plantillas"))

    campos_requeridos = [c["nombre"] for c in plantilla.get("campos", []) if c.get("requerido")]
    datos = {}
    faltan = []
    for campo in campos_requeridos:
        valor = request.form.get(campo, "").strip()
        if not valor:
            faltan.append(campo)
        datos[campo] = html.escape(valor) if valor else ""

    for campo in plantilla.get("campos", []):
        if campo["nombre"] not in datos:
            valor = request.form.get(campo["nombre"], "").strip()
            datos[campo["nombre"]] = html.escape(valor) if valor else ""

    if faltan:
        flash(f"Faltan campos requeridos: {', '.join(faltan)}", "error")
        return redirect(url_for("documentos.ver_plantilla", slug=slug))

    pdf_bytes = generar_pdf_plantilla(slug, datos)
    if not pdf_bytes:
        flash("Error al generar el PDF", "error")
        return redirect(url_for("documentos.ver_plantilla", slug=slug))

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{slug}.pdf",
    )
