import pytest


@pytest.fixture(autouse=True)
def csrf_activo(app):
    app.config["CSRF_DISABLED"] = False


class TestCSRF:
    def test_post_guardar_jornada_sin_token_rechazado(self, client):
        resp = client.post("/jornada/guardar", data={
            "employee_id": "test-employee",
            "fecha": "2026-06-15",
            "inicio[]": ["08:00"],
            "fin[]": ["12:00"],
        })
        assert resp.status_code == 400

    def test_post_parametros_sin_token_rechazado(self, client):
        resp = client.post("/config/parametros", data={
            "smlmv": "9999999", "auxilio_transporte": "0",
            "divisor_horas_antes_julio": "220",
            "divisor_horas_desde_julio": "210",
            "fecha_cambio_jornada": "2026-07-15", "hora_inicio_nocturno": "18",
            "recargo_nocturno": "0.5", "recargo_dominical": "1.0",
            "hora_extra_diurna": "0.5", "hora_extra_nocturna": "1.0",
            "umbral_horas_extra_dia": "12", "deduccion_salud": "10",
            "deduccion_pension": "10",
            "smtp_host": "", "smtp_port": "587",
            "smtp_user": "", "smtp_password": "", "smtp_from": "",
        })
        assert resp.status_code == 400

    def test_post_crear_empleado_sin_token_rechazado(self, client, empleado_valido):
        resp = client.post("/config/empleados", data=empleado_valido)
        assert resp.status_code == 400

    def test_post_con_token_valido_aceptado(self, client):
        with client.session_transaction() as sess:
            sess["_csrf_token"] = "token-de-prueba"
        resp = client.post("/jornada/guardar", data={
            "employee_id": "test-employee",
            "fecha": "2026-06-15",
            "inicio[]": ["08:00"],
            "fin[]": ["12:00"],
            "csrf_token": "token-de-prueba",
        })
        assert resp.status_code in (200, 302)

    def test_post_con_token_incorrecto_rechazado(self, client):
        with client.session_transaction() as sess:
            sess["_csrf_token"] = "token-de-prueba"
        resp = client.post("/jornada/guardar", data={
            "employee_id": "test-employee",
            "fecha": "2026-06-15",
            "inicio[]": ["08:00"],
            "fin[]": ["12:00"],
            "csrf_token": "token-malo",
        })
        assert resp.status_code == 400

    def test_formularios_incluyen_token(self, client):
        resp = client.get("/jornada/nueva")
        html = resp.data.decode()
        assert "csrf_token" in html
