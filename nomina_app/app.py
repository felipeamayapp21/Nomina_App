import json
import os
from datetime import date
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, request, abort
from flask_login import current_user, login_required

load_dotenv()

from utils.auth import init_app as init_auth, ensure_default_admin, get_csrf_token, validar_csrf
from routes.auth import auth_bp
from routes.jornada import jornada_bp
from routes.dashboard import dashboard_bp
from routes.configuracion import config_bp
from routes.liquidacion import liquidacion_bp
from routes.documentos import documentos_bp
from routes.propinas import propinas_bp
from routes.equipo import equipo_bp
from routes.whatsapp import whatsapp_bp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24).hex())

init_auth(app)
ensure_default_admin()

app.register_blueprint(auth_bp)
app.register_blueprint(jornada_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(config_bp)
app.register_blueprint(liquidacion_bp)
app.register_blueprint(documentos_bp)
app.register_blueprint(propinas_bp)
app.register_blueprint(equipo_bp)
app.register_blueprint(whatsapp_bp)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

PUBLIC_ROUTES = {"auth.login", "auth.registro", "auth.recuperar", "auth.restablecer", "static"}


@app.before_request
def check_auth():
    if app.config.get("LOGIN_DISABLED"):
        return
    if request.endpoint in PUBLIC_ROUTES or request.endpoint is None:
        return
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=request.url))


@app.before_request
def check_csrf():
    if app.config.get("CSRF_DISABLED"):
        return
    if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return
    if request.endpoint is None:
        return
    token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    if not validar_csrf(token):
        abort(400, description="Token CSRF invalido o ausente")


@app.context_processor
def inject_now():
    today = date.today()
    return {
        "now": today,
        "now_ym": today.strftime("%Y-%m"),
        "csrf_token": get_csrf_token,
    }


@app.route("/")
@login_required
def index():
    employees = []
    emp_dir = os.path.join(DATA_DIR, "employees")
    os.makedirs(emp_dir, exist_ok=True)
    for fname in sorted(os.listdir(emp_dir)):
        if fname.endswith(".json"):
            with open(os.path.join(emp_dir, fname), "r", encoding="utf-8") as f:
                employees.append(json.load(f))
    return render_template("index.html", employees=employees)


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
