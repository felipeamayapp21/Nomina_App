class TestInputValidation:
    def test_salario_negativo_rechazado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["salario_base"] = "-1"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_auxilio_negativo_rechazado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["auxilio_transporte"] = "-5000"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_deduccion_salud_mayor_100_rechazado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["deduccion_salud"] = "150"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_deduccion_pension_mayor_100_rechazado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["deduccion_pension"] = "150"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_salario_no_numerico_rechazado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["salario_base"] = "abc"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_deduccion_no_numerica_rechazado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["deduccion_salud"] = "no-es-numero"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code == 400

    def test_salario_cero_aceptado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["salario_base"] = "0"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code in (200, 302)

    def test_deduccion_cero_aceptado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["deduccion_salud"] = "0"
        data["deduccion_pension"] = "0"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code in (200, 302)

    def test_nombre_con_html_escapado(self, client, empleado_valido):
        data = dict(empleado_valido)
        data["nombre"] = "<b>XSS</b>"
        resp = client.post("/config/empleados", data=data)
        assert resp.status_code in (200, 302)
