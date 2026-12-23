"""Authentication utilities — User model, password hashing, LoginManager."""
import os
import secrets
from datetime import datetime, timedelta, timezone
from flask import redirect, request, url_for
from flask_login import LoginManager, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from utils.storage import leer_json, escribir_json

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
USERS_PATH = os.path.join(DATA_DIR, "auth", "users.json")

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Debes iniciar sesion para acceder."
login_manager.login_message_category = "error"


class User(UserMixin):
    def __init__(self, id, nombre, correo, password_hash, rol="empleado",
                 employee_id=None, reset_token=None, reset_expiry=None):
        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.password_hash = password_hash
        self.rol = rol
        self.employee_id = employee_id
        self.reset_token = reset_token
        self.reset_expiry = reset_expiry

    def set_reset_token(self, token, hours=1):
        self.reset_token = token
        self.reset_expiry = (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()
        _save_user_field(self.id, "reset_token", self.reset_token)
        _save_user_field(self.id, "reset_expiry", self.reset_expiry)

    def clear_reset_token(self):
        self.reset_token = None
        self.reset_expiry = None
        _save_user_field(self.id, "reset_token", None)
        _save_user_field(self.id, "reset_expiry", None)

    @staticmethod
    def get(user_id):
        users = _load_users()
        data = users.get(user_id)
        if not data:
            return None
        return User(
            id=user_id,
            nombre=data.get("nombre", ""),
            correo=data.get("correo", ""),
            password_hash=data.get("password_hash", ""),
            rol=data.get("rol", "empleado"),
            employee_id=data.get("employee_id"),
            reset_token=data.get("reset_token"),
            reset_expiry=data.get("reset_expiry"),
        )

    @staticmethod
    def get_by_correo(correo):
        users = _load_users()
        for uid, data in users.items():
            if data.get("correo", "").lower() == correo.lower():
                return User.get(uid)
        return None

    @property
    def is_admin(self):
        return self.rol == "admin"

    @property
    def is_empresario(self):
        return self.rol in ("admin", "empresario")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "correo": self.correo,
            "password_hash": self.password_hash,
            "rol": self.rol,
            "employee_id": self.employee_id,
            "reset_token": self.reset_token,
            "reset_expiry": self.reset_expiry,
        }


def init_app(app):
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.get(user_id)


def crear_usuario(id, nombre, correo, password, rol="empleado", employee_id=None):
    users = _load_users()
    if id in users:
        return False, "El ID de usuario ya existe"
    for udata in users.values():
        if udata.get("correo", "").lower() == correo.lower():
            return False, "El correo ya esta registrado"
    users[id] = {
        "id": id,
        "nombre": nombre,
        "correo": correo,
        "password_hash": generate_password_hash(password),
        "rol": rol,
        "employee_id": employee_id or None,
        "reset_token": None,
        "reset_expiry": None,
    }
    _save_users(users)
    return True, "Usuario creado"


def autenticar(correo, password):
    user = User.get_by_correo(correo)
    if not user:
        return None
    if check_password_hash(user.password_hash, password):
        return user
    return None


def ensure_default_admin():
    """Create a default admin user if no users exist.

    The password comes from the ADMIN_PASSWORD environment variable.
    If it is missing, a random password is generated and printed once
    to the console (never persisted in plain text).
    """
    users = _load_users()
    if not users:
        admin_password = os.environ.get("ADMIN_PASSWORD")
        if not admin_password:
            admin_password = secrets.token_urlsafe(16)
            print(
                "=" * 60,
                "ADMIN_PASSWORD no configurada. Contrasena admin generada:",
                admin_password,
                "(guardala y configurada como variable de entorno)",
                "=" * 60,
                sep="\n",
            )
        users["admin"] = {
            "id": "admin",
            "nombre": "Administrador",
            "correo": "admin@nomina.com",
            "password_hash": generate_password_hash(admin_password),
            "rol": "admin",
            "reset_token": None,
            "reset_expiry": None,
        }
        _save_users(users)


def _load_users():
    data = leer_json(USERS_PATH, default={})
    return data


def _save_users(users):
    os.makedirs(os.path.dirname(USERS_PATH), exist_ok=True)
    escribir_json(USERS_PATH, users)


def _save_user_field(user_id, field, value):
    users = _load_users()
    if user_id in users:
        users[user_id][field] = value
        _save_users(users)


def get_csrf_token() -> str:
    from flask import session
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_hex(16)
        session["_csrf_token"] = token
    return token


def validar_csrf(token: str | None) -> bool:
    if not token:
        return False
    return secrets.compare_digest(token, get_csrf_token())


def required_roles(*roles):
    """Decorator factory for role-based route protection.

    Respects LOGIN_DISABLED for testing (same as @login_required).
    """
    from functools import wraps
    from flask import flash, current_app
    from flask_login import current_user

    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if current_app.config.get("LOGIN_DISABLED"):
                return f(*args, **kwargs)
            if not current_user.is_authenticated:
                return redirect(url_for("auth.login", next=request.url))
            if current_user.rol not in roles:
                flash("No tienes permisos para acceder a esta seccion", "error")
                return redirect(url_for("index"))
            return f(*args, **kwargs)
        return wrapped
    return decorator


def get_filtered_employee_id():
    """For 'empleado' role, return their linked employee_id.
    For admin/empresario, return None (no filter).
    """
    from flask_login import current_user
    if getattr(current_user, "rol", None) == "empleado" and current_user.employee_id:
        return current_user.employee_id
    return None
