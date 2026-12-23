import os


class TestPathTraversal:
    def test_employee_id_previene_path_traversal(self, client, test_data_dir):
        resp = client.get(
            "/jornada/historial?employee_id=../../parametros.json&mes=2026-06"
        )
        assert resp.status_code == 400
        parametros = os.path.join(test_data_dir, "config", "parametros.json")
        assert os.path.exists(parametros)

    def test_guardar_jornada_rechaza_path_traversal(self, client):
        resp = client.post("/jornada/guardar", data={
            "employee_id": "../../config/parametros",
            "fecha": "2026-06-15",
            "inicio[]": ["08:00"],
            "fin[]": ["12:00"],
        })
        assert resp.status_code == 400

    def test_eliminar_jornada_path_traversal(self, client):
        resp = client.post("/jornada/eliminar/2026-06-15", data={
            "employee_id": "../../config/parametros",
        })
        assert resp.status_code == 400

    def test_employee_id_vacio_no_crashea(self, client):
        resp = client.get("/jornada/historial?employee_id=&mes=2026-06")
        assert resp.status_code in (200, 302)

    def test_employee_id_con_caracteres_especiales(self, client):
        resp = client.get(
            '/jornada/historial?employee_id=<script>alert(1)</script>&mes=2026-06'
        )
        assert resp.status_code == 400

    def test_mes_invalido_rechazado(self, client):
        resp = client.get("/jornada/historial?employee_id=test-employee&mes=2026-13")
        assert resp.status_code == 400

    def test_fecha_invalida_rechazada(self, client):
        resp = client.get("/jornada/editar/2026-99-99?employee_id=test-employee")
        assert resp.status_code == 400

    def test_dashboard_api_mes_invalido(self, client):
        resp = client.get("/dashboard/api/2026-13")
        assert resp.status_code == 400
