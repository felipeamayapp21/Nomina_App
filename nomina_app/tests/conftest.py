import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


def _build_test_data(tmp_path):
    data_dir = tmp_path / "data"
    emp_dir = data_dir / "employees"
    jorn_dir = data_dir / "jornadas" / "test-employee"
    cfg_dir = data_dir / "config"
    auth_dir = data_dir / "auth"

    emp_dir.mkdir(parents=True)
    jorn_dir.mkdir(parents=True)
    cfg_dir.mkdir(parents=True)
    auth_dir.mkdir(parents=True)

    json.dump({
        "auxilio_transporte": 249095,
        "deduccion_salud": 0.04,
        "deduccion_pension": 0.04,
        "smlmv": 1750905,
    }, open(cfg_dir / "parametros.json", "w", encoding="utf-8"))

    emp = {
        "id": "test-employee",
        "nombre": "Test Employee",
        "cedula": "1234567890",
        "correo": "test@example.com",
        "cargo": "Developer",
        "fecha_ingreso": "2024-01-01",
        "tipo_contrato": "indefinido",
        "salario_base": 1750905,
        "horas_ordinarias_dia": 8,
        "dias_semana": 6,
        "tiene_auxilio_transporte": True,
        "auxilio_transporte": 249095,
        "deduccion_salud": 0.04,
        "deduccion_pension": 0.04,
    }
    json.dump(emp, open(emp_dir / "test-employee.json", "w", encoding="utf-8"))

    json.dump({
        "2026-06-01": {
            "fecha": "2026-06-01",
            "bloques": [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "17:00"}],
            "observaciones": "",
        },
        "2026-06-02": {
            "fecha": "2026-06-02",
            "bloques": [{"inicio": "08:00", "fin": "12:00"}, {"inicio": "13:00", "fin": "17:00"}],
            "observaciones": "",
        },
    }, open(jorn_dir / "2026-06.json", "w", encoding="utf-8"))

    from werkzeug.security import generate_password_hash
    users = {
        "test-admin": {
            "id": "test-admin",
            "nombre": "Test Admin",
            "correo": "admin@test.com",
            "password_hash": generate_password_hash("admin123"),
            "rol": "admin",
        },
    }
    json.dump(users, open(auth_dir / "users.json", "w", encoding="utf-8"))

    return str(data_dir)


@pytest.fixture
def test_data_dir(tmp_path):
    return _build_test_data(tmp_path)


@pytest.fixture
def app(monkeypatch, test_data_dir):
    import routes.jornada
    import routes.dashboard
    import routes.configuracion
    import routes.liquidacion
    import routes.equipo
    import routes.propinas
    import routes.documentos
    import routes.whatsapp
    import modules.pdf_generator
    import modules.email_sender
    import modules.documentos
    import modules.pais_config
    import modules.calculos
    import utils.auth
    import app as app_module

    for mod in [routes.jornada, routes.dashboard, routes.configuracion,
                routes.liquidacion, routes.equipo, routes.propinas,
                routes.whatsapp]:
        monkeypatch.setattr(mod, "DATA_DIR", test_data_dir)
    for mod in [modules.pdf_generator, modules.email_sender, modules.documentos]:
        monkeypatch.setattr(mod, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(modules.calculos, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(modules.pais_config, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(modules.pais_config, "PAISES_DIR",
                        os.path.join(test_data_dir, "paises"))
    monkeypatch.setattr(modules.pais_config, "PAIS_ACTUAL_PATH",
                        os.path.join(test_data_dir, "config", "pais_actual.json"))
    monkeypatch.setattr(app_module, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(utils.auth, "USERS_PATH",
                        os.path.join(test_data_dir, "auth", "users.json"))

    app_module.app.config["TESTING"] = True
    app_module.app.config["SERVER_NAME"] = "localhost.localdomain"
    app_module.app.config["LOGIN_DISABLED"] = True
    app_module.app.config["CSRF_DISABLED"] = True
    return app_module.app


@pytest.fixture
def client(app):
    with app.test_client() as c:
        yield c


@pytest.fixture
def empleado_valido():
    return {
        "id": "new-employee",
        "nombre": "Juan Perez",
        "cedula": "987654321",
        "correo": "juan@example.com",
        "cargo": "Analista",
        "fecha_ingreso": "2025-01-15",
        "tipo_contrato": "indefinido",
        "salario_base": "1500000",
        "horas_ordinarias_dia": "8",
        "dias_semana": "6",
        "tiene_auxilio_transporte": "on",
        "auxilio_transporte": "200000",
        "deduccion_salud": "4",
        "deduccion_pension": "4",
    }


@pytest.fixture
def sample_employee():
    """Return a dict matching the sample employee seeded in test data."""
    return {
        "id": "test-employee",
        "nombre": "Test Employee",
        "salario_base": 1750905,
        "tiene_auxilio_transporte": True,
        "auxilio_transporte": 249095,
        "dias_semana": 6,
    }
