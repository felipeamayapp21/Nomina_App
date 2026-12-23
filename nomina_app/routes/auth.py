"""Auth routes — login, register, logout, password recovery."""
import secrets
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from utils.auth import autenticar, crear_usuario, User, _save_users, _load_users
from modules.email_sender import enviar_correo_recuperacion

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _next_seguro(next_url):
    ref = urlparse(request.host_url)
    test = urlparse(urljoin(request.host_url, next_url))
    if test.scheme in ("http", "https") and ref.netloc == test.netloc:
        return test.geturl()
    return url_for("index")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "")
        next_url = _next_seguro(request.args.get("next", url_for("index")))
        user = autenticar(correo, password)
        if user:
            login_user(user, remember=True)
            flash(f"Bienvenido, {user.nombre}", "success")
            return redirect(next_url)
        flash("Correo o contrasena incorrectos", "error")
    return render_template("auth/login.html")


@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        id_usuario = request.form.get("id", "").strip()
        nombre = request.form.get("nombre", "").strip()
        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")
        employee_id = request.form.get("employee_id", "").strip() or None

        errores = []
        if not id_usuario:
            errores.append("El ID de usuario es obligatorio")
        if not nombre:
            errores.append("El nombre es obligatorio")
        if not correo:
            errores.append("El correo es obligatorio")
        if len(password) < 6:
            errores.append("La contrasena debe tener al menos 6 caracteres")
        if password != password2:
            errores.append("Las contrasenas no coinciden")

        if not errores:
            ok, msg = crear_usuario(id_usuario, nombre, correo, password, employee_id=employee_id)
            if ok:
                flash("Cuenta creada. Ahora puedes iniciar sesion.", "success")
                return redirect(url_for("auth.login"))
            errores.append(msg)

        for e in errores:
            flash(e, "error")

    return render_template("auth/registro.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesion cerrada", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/recuperar", methods=["GET", "POST"])
def recuperar():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        correo = request.form.get("correo", "").strip()
        user = User.get_by_correo(correo)
        if user:
            token = secrets.token_urlsafe(32)
            user.set_reset_token(token)
            link = url_for("auth.restablecer", token=token, _external=True)
            res = enviar_correo_recuperacion(correo, link)
            if res["ok"]:
                flash("Revisa tu correo para restablecer la contrasena", "success")
            else:
                flash("No se pudo enviar el correo. Intenta mas tarde.", "error")
        else:
            flash("Si el correo esta registrado, recibiras un enlace.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/recuperar.html")


@auth_bp.route("/restablecer/<token>", methods=["GET", "POST"])
def restablecer(token):
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    users = _load_users()
    target_user = None
    for uid, data in users.items():
        if data.get("reset_token") == token:
            expiry = data.get("reset_expiry")
            if expiry:
                try:
                    exp = datetime.fromisoformat(expiry)
                    if exp > datetime.now(timezone.utc):
                        target_user = User.get(uid)
                        break
                except (ValueError, TypeError):
                    pass

    if not target_user:
        flash("Enlace invalido o expirado. Solicita uno nuevo.", "error")
        return redirect(url_for("auth.recuperar"))

    if request.method == "POST":
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")
        if len(password) < 6:
            flash("La contrasena debe tener al menos 6 caracteres", "error")
        elif password != password2:
            flash("Las contrasenas no coinciden", "error")
        else:
            users = _load_users()
            users[target_user.id]["password_hash"] = generate_password_hash(password)
            users[target_user.id]["reset_token"] = None
            users[target_user.id]["reset_expiry"] = None
            _save_users(users)
            flash("Contrasena actualizada. Inicia sesion.", "success")
            return redirect(url_for("auth.login"))

    return render_template("auth/restablecer.html", token=token)
