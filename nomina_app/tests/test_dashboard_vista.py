import json
import os
import re


def _meses_data(html):
    m = re.search(
        r'<script type="application/json" id="meses-data">(.*?)</script>',
        html, re.S,
    )
    assert m, "bloque meses-data no encontrado"
    return json.loads(m.group(1))


class TestVistaDashboard:
    def test_precarga_empleado_y_mes(self, client):
        resp = client.get("/dashboard/?employee_id=test-employee&mes=2026-06")
        html = resp.data.decode("utf-8")
        assert resp.status_code == 200
        assert re.search(
            r'<option value="test-employee" selected>', html
        ), "el empleado no viene preseleccionado"
        assert 'value="2026-06"' in html

    def test_precarga_unico_empleado(self, client):
        resp = client.get("/dashboard/")
        html = resp.data.decode("utf-8")
        assert resp.status_code == 200
        assert re.search(r'<option value="test-employee" selected>', html)

    def test_meses_con_datos(self, client):
        resp = client.get("/dashboard/?employee_id=test-employee")
        data = _meses_data(resp.data.decode("utf-8"))
        assert data == {"test-employee": ["2026-06"]}

    def test_mes_invalido_rechazado(self, client):
        assert client.get("/dashboard/no-valido").status_code == 400

    def test_empleado_inexistente_rechazado(self, client):
        assert client.get("/dashboard/?employee_id=no-existe").status_code == 400

    def test_empleado_con_path_traversal_rechazado(self, client):
        resp = client.get("/dashboard/?employee_id=../../config")
        assert resp.status_code == 400


class TestWhatsAppAlDashboard:
    def test_jornada_registrada_por_whatsapp_se_calcula(self, client, test_data_dir):
        turnos = json.dumps([
            {"fecha": "2026-06-20",
             "bloques": [{"inicio": "08:00", "fin": "12:00"},
                         {"inicio": "13:00", "fin": "17:00"}]},
            {"fecha": "2026-06-21",
             "bloques": [{"inicio": "08:00", "fin": "12:00"},
                         {"inicio": "13:00", "fin": "17:00"}]},
        ])
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": turnos,
            "fecha_sel": ["2026-06-20", "2026-06-21"],
        })
        assert resp.status_code == 302

        api = client.get("/dashboard/api/test-employee/2026-06").json["test-employee"]
        assert api["dias_laborados"] == 4
        assert api["total_horas"] == 32.0
        assert api["total_neto"] > 0
        assert len(api["detalle_dias"]) == 4

        resp = client.get("/dashboard/?employee_id=test-employee&mes=2026-06")
        assert "2026-06" in _meses_data(resp.data.decode("utf-8"))["test-employee"]

    def test_link_a_dashboard_desde_historial(self, client):
        resp = client.get(
            "/jornada/historial?employee_id=test-employee&mes=2026-06"
        )
        html = resp.data.decode("utf-8")
        assert "/dashboard/?employee_id=test-employee&mes=2026-06" in html
