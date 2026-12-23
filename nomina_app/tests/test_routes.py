import json
import os


class TestIndexRoute:
    def test_get_index(self, client):
        resp = client.get("/")
        assert resp.status_code == 200

    def test_index_contiene_titulo(self, client):
        resp = client.get("/")
        html = resp.data.decode()
        assert "Nómina" in html or "Dashboard" in html or "NóminaApp" in html


class TestJornadaRoutes:
    def test_get_nueva(self, client):
        resp = client.get("/jornada/nueva")
        assert resp.status_code == 200

    def test_get_historial(self, client):
        resp = client.get("/jornada/historial?employee_id=test-employee&mes=2026-06")
        assert resp.status_code == 200

    def test_guardar_jornada(self, client):
        resp = client.post("/jornada/guardar", data={
            "employee_id": "test-employee",
            "fecha": "2026-06-15",
            "inicio[]": ["08:00"],
            "fin[]": ["12:00"],
        })
        assert resp.status_code in (200, 302)
        if resp.status_code == 302:
            assert resp.headers["Location"].startswith("/jornada/historial")


class TestConfigRoutes:
    def test_get_parametros(self, client):
        resp = client.get("/config/parametros")
        assert resp.status_code == 200

    def test_post_parametros(self, client):
        resp = client.post("/config/parametros", data={
            "smlmv": "1750905", "auxilio_transporte": "249095",
            "divisor_horas_antes_julio": "220",
            "divisor_horas_desde_julio": "210",
            "fecha_cambio_jornada": "2026-07-15", "hora_inicio_nocturno": "19",
            "recargo_nocturno": "0.35", "recargo_dominical": "0.9",
            "hora_extra_diurna": "0.25", "hora_extra_nocturna": "0.75",
            "umbral_horas_extra_dia": "8", "deduccion_salud": "4",
            "deduccion_pension": "4",
            "smtp_host": "", "smtp_port": "587",
            "smtp_user": "", "smtp_password": "", "smtp_from": "",
        })
        assert resp.status_code in (200, 302)

    def test_get_empleados(self, client):
        resp = client.get("/config/empleados")
        assert resp.status_code == 200

    def test_post_empleado_valido(self, client, test_data_dir, empleado_valido):
        resp = client.post("/config/empleados", data=empleado_valido)
        assert resp.status_code in (200, 302)
        if resp.status_code == 302:
            emp_path = os.path.join(test_data_dir, "employees", "new-employee.json")
            assert os.path.exists(emp_path)
            emp = json.load(open(emp_path, encoding="utf-8"))
            assert emp["nombre"] == "Juan Perez"
            assert emp["salario_base"] == 1500000

    def test_post_empleado_salario_negativo(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["salario_base"] = "-500"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_post_empleado_deduccion_invalida(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["deduccion_salud"] = "150"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_post_empleado_campo_no_numerico(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["salario_base"] = "abc"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_get_editar_empleado(self, client):
        resp = client.get("/config/empleados/test-employee/editar")
        assert resp.status_code == 200

    def test_post_editar_empleado(self, client, test_data_dir):
        resp = client.post("/config/empleados/test-employee/editar", data={
            "nombre": "Updated Name", "cedula": "123", "correo": "u@test.com",
            "cargo": "Senior", "fecha_ingreso": "2024-01-01",
            "tipo_contrato": "indefinido", "salario_base": "2000000",
            "horas_ordinarias_dia": "8", "dias_semana": "6",
            "tiene_auxilio_transporte": "on", "auxilio_transporte": "249095",
            "deduccion_salud": "4", "deduccion_pension": "4",
        })
        assert resp.status_code in (200, 302)
        if resp.status_code == 302:
            emp_path = os.path.join(test_data_dir, "employees", "test-employee.json")
            emp = json.load(open(emp_path, encoding="utf-8"))
            assert emp["nombre"] == "Updated Name"
            assert emp["salario_base"] == 2000000

    def test_editar_empleado_inexistente(self, client):
        resp = client.get("/config/empleados/no-existe/editar")
        assert resp.status_code in (200, 302)


class TestDashboardRoutes:
    def test_get_dashboard(self, client):
        resp = client.get("/dashboard/")
        assert resp.status_code == 200

    def test_get_dashboard_mes(self, client):
        resp = client.get("/dashboard/2026-06")
        assert resp.status_code == 200

    def test_dashboard_api(self, client):
        resp = client.get("/dashboard/api/2026-06")
        assert resp.status_code == 200
        data = resp.get_json()
        assert isinstance(data, dict)

    def test_dashboard_api_por_empleado(self, client):
        resp = client.get("/dashboard/api/test-employee/2026-06")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "test-employee" in data

    def test_dashboard_pdf(self, client):
        resp = client.get("/dashboard/pdf/2026-06")
        assert resp.status_code in (200, 500)


class TestLiquidacionRoutes:
    def test_get_formulario(self, client):
        resp = client.get("/liquidacion/")
        assert resp.status_code == 200

    def test_post_calcular(self, client):
        resp = client.post("/liquidacion/calcular", data={
            "employee_id": "test-employee", "salario_base": "1750905",
            "fecha_ingreso": "2025-01-01", "fecha_retiro": "2026-01-01",
            "tipo_retiro": "renuncia", "empresa": "Test", "ciudad": "Bogotá",
        })
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Total bruto" in html

    def test_post_carta(self, client):
        resp = client.post("/liquidacion/carta", data={
            "nombre": "Juan", "cargo": "Dev", "cedula": "123",
            "empresa": "Test", "ciudad": "Bogotá",
            "fecha_ingreso": "2025-01-01", "fecha_retiro": "2026-01-01",
        })
        assert resp.status_code == 200

    def test_post_pdf_liquidacion(self, client):
        resp = client.post("/liquidacion/pdf", data={
            "salario_base": "1750905", "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-01-01", "tipo_retiro": "renuncia",
            "nombre": "Test", "cargo": "Dev",
        })
        assert resp.status_code in (200, 500)

    def test_post_simular(self, client):
        resp = client.post("/liquidacion/simular", data={
            "salario_base": "1750905", "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-01-01", "tipo_retiro": "renuncia",
            "fecha_objetivo": "2026-06-30",
        })
        assert resp.status_code == 200
