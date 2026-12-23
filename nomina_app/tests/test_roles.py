"""Tests for role-based access control (Fase 4)."""
import pytest


def _seed_three_roles(app, tmp_data_dir):
    """Create one user per role: admin, empresario, empleado."""
    import os
    from utils.auth import USERS_PATH, _save_users
    with app.app_context():
        _save_users({
            "admin1": {"id": "admin1", "nombre": "Admin User", "correo": "admin@test.com",
                        "password_hash": "pbkdf2:sha256:dummy", "rol": "admin"},
            "emp1": {"id": "emp1", "nombre": "Empresario User", "correo": "emp@test.com",
                      "password_hash": "pbkdf2:sha256:dummy", "rol": "empresario"},
            "emp2": {"id": "emp2", "nombre": "Empleado User", "correo": "emp2@test.com",
                      "password_hash": "pbkdf2:sha256:dummy", "rol": "empleado"},
        })


def _login(client, user_id):
    """Simulate login by setting session directly."""
    with client.session_transaction() as sess:
        sess["_user_id"] = user_id
        sess["_fresh"] = True


class TestEquipoRoles:
    def test_empleado_cannot_access_equipo(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp2")
        resp = client.get("/equipo/")
        assert resp.status_code in (302, 403)

    def test_empresario_can_access_equipo(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp1")
        resp = client.get("/equipo/")
        assert resp.status_code == 200

    def test_admin_can_access_equipo(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "admin1")
        resp = client.get("/equipo/")
        assert resp.status_code == 200


class TestConfigParametrosRoles:
    def test_empleado_cannot_access_parametros(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp2")
        resp = client.get("/config/parametros")
        assert resp.status_code in (302, 403)

    def test_empresario_cannot_access_parametros(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp1")
        resp = client.get("/config/parametros")
        assert resp.status_code in (302, 403)

    def test_admin_can_access_parametros(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "admin1")
        resp = client.get("/config/parametros")
        assert resp.status_code == 200


class TestConfigPaisRoles:
    def test_empleado_cannot_access_pais(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp2")
        resp = client.get("/config/pais")
        assert resp.status_code in (302, 403)

    def test_empresario_cannot_access_pais(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp1")
        resp = client.get("/config/pais")
        assert resp.status_code in (302, 403)

    def test_admin_can_access_pais(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "admin1")
        resp = client.get("/config/pais")
        assert resp.status_code == 200


class TestConfigEmpleadosRoles:
    def test_empleado_cannot_access_empleados(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp2")
        resp = client.get("/config/empleados")
        assert resp.status_code in (302, 403)

    def test_empresario_can_access_empleados(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "emp1")
        resp = client.get("/config/empleados")
        assert resp.status_code == 200

    def test_admin_can_access_empleados(self, client, app, test_data_dir):
        _seed_three_roles(app, test_data_dir)
        app.config["LOGIN_DISABLED"] = False
        _login(client, "admin1")
        resp = client.get("/config/empleados")
        assert resp.status_code == 200
