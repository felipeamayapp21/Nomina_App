import html as html_lib
import json
import os
import re

MENSAJE = "*lun 05-01-26*\n8-12/13-17\n*mie 07-01-26*\n9-18"


def _valor_input(doc, nombre):
    """Lee un input como lo haría el navegador (decodificando entidades)."""
    m = re.search(
        r'<input[^>]*name="%s"[^>]*value="([^"]*)"' % re.escape(nombre), doc
    )
    assert m, f"input {nombre} no encontrado en el HTML"
    return html_lib.unescape(m.group(1))


def _turnos_fecha(fecha, inicio="08:00", fin="12:00"):
    return json.dumps([{"fecha": fecha, "bloques": [{"inicio": inicio, "fin": fin}]}])


class TestExtraccion:
    def test_get_pagina(self, client):
        resp = client.get("/whatsapp/")
        assert resp.status_code == 200
        assert 'name="fecha_sel"' not in resp.data.decode()

    def test_extraer_turnos_muestra_formulario_registro(self, client):
        resp = client.post("/whatsapp/", data={
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": MENSAJE,
        })
        html = resp.data.decode()
        assert resp.status_code == 200
        assert "2026-01-05" in html
        assert "2026-01-07" in html
        assert 'name="employee_id"' in html
        assert "test-employee" in html

    def test_extraer_sin_coincidencias(self, client):
        resp = client.post("/whatsapp/", data={
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": "hola, no hay horarios aca",
        })
        assert resp.status_code == 200
        assert "No se encontraron turnos" in resp.data.decode()

    def test_empleado_unico_viene_preseleccionado(self, client):
        resp = client.post("/whatsapp/", data={
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": MENSAJE,
        })
        html = resp.data.decode()
        assert re.search(r'<option value="test-employee" selected>', html), (
            "el empleado destino no viene preseleccionado"
        )

    def test_mensaje_con_fecha_y_horas_en_la_misma_linea(self, client):
        resp = client.post("/whatsapp/", data={
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": "lun 20-07-26 8-12/13-17",
        })
        html = resp.data.decode()
        assert resp.status_code == 200
        assert "2026-07-20" in html
        assert "name=\"fecha_sel\"" in html


class TestRegistrar:
    def test_registrar_ok(self, client, test_data_dir):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": _turnos_fecha("2026-06-10"),
            "fecha_sel": ["2026-06-10"],
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": MENSAJE,
        })
        assert resp.status_code == 302
        assert "/jornada/historial" in resp.headers["Location"]

        ruta = os.path.join(test_data_dir, "jornadas", "test-employee", "2026-06.json")
        data = json.load(open(ruta, encoding="utf-8"))
        assert "2026-06-10" in data
        assert data["2026-06-10"]["bloques"][0]["inicio"] == "08:00"
        assert data["2026-06-10"]["pago_bruto"] > 0

    def test_registrar_con_observaciones(self, client, test_data_dir):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": _turnos_fecha("2026-06-11"),
            "fecha_sel": ["2026-06-11"],
            "observaciones": "Traído de WhatsApp",
        })
        assert resp.status_code == 302
        ruta = os.path.join(test_data_dir, "jornadas", "test-employee", "2026-06.json")
        data = json.load(open(ruta, encoding="utf-8"))
        assert data["2026-06-11"]["observaciones"] == "Traído de WhatsApp"

    def test_registrar_conflicto_no_guarda_nada(self, client, test_data_dir):
        ruta = os.path.join(test_data_dir, "jornadas", "test-employee", "2026-06.json")
        antes = json.load(open(ruta, encoding="utf-8"))

        turnos = json.dumps([
            {"fecha": "2026-06-01", "bloques": [{"inicio": "08:00", "fin": "12:00"}]},
            {"fecha": "2026-06-20", "bloques": [{"inicio": "08:00", "fin": "12:00"}]},
        ])
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": turnos,
            "fecha_sel": ["2026-06-01", "2026-06-20"],
        })
        html = resp.data.decode()
        assert resp.status_code == 200
        assert "ya tiene jornada registrada" in html
        assert "2026-06-01" in html
        assert 'id="form-registrar"' in html

        despues = json.load(open(ruta, encoding="utf-8"))
        assert despues == antes
        assert "2026-06-20" not in despues

    def test_registrar_sin_seleccion(self, client, test_data_dir):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": _turnos_fecha("2026-06-12"),
        })
        html = resp.data.decode()
        assert resp.status_code == 200
        assert "Seleccioná al menos un día" in html

        ruta = os.path.join(test_data_dir, "jornadas", "test-employee", "2026-06.json")
        data = json.load(open(ruta, encoding="utf-8"))
        assert "2026-06-12" not in data

    def test_registrar_empleado_inexistente(self, client):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "nadie-999",
            "turnos": _turnos_fecha("2026-06-13"),
            "fecha_sel": ["2026-06-13"],
        })
        assert resp.status_code == 400

    def test_registrar_id_invalido(self, client):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "../../config",
            "turnos": _turnos_fecha("2026-06-14"),
            "fecha_sel": ["2026-06-14"],
        })
        assert resp.status_code == 400

    def test_registrar_turnos_malformados(self, client):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": "no-es-json",
            "fecha_sel": ["2026-06-15"],
        })
        assert resp.status_code == 400

    def test_registrar_fecha_invalida(self, client):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": _turnos_fecha("2026-13-45"),
            "fecha_sel": ["2026-13-45"],
        })
        assert resp.status_code == 400

    def test_registrar_hora_invalida(self, client):
        resp = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": _turnos_fecha("2026-06-16", inicio="8am", fin="12"),
            "fecha_sel": ["2026-06-16"],
        })
        assert resp.status_code == 400


class TestFlujoDesdeHTML:
    """Simula el navegador: extrae del HTML renderizado lo que se enviaría."""

    def test_registro_completo_como_lo_hace_el_navegador(self, client, test_data_dir):
        resp = client.post("/whatsapp/", data={
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": MENSAJE,
        })
        doc = resp.data.decode("utf-8")
        assert resp.status_code == 200

        turnos_json = _valor_input(doc, "turnos")
        assert json.loads(turnos_json)
        fechas = re.findall(
            r'<input[^>]*type="checkbox"[^>]*name="fecha_sel"[^>]*value="([^"]*)"', doc
        )
        assert fechas == ["2026-01-05", "2026-01-07"]

        resp2 = client.post("/whatsapp/registrar", data={
            "employee_id": "test-employee",
            "turnos": turnos_json,
            "fecha_sel": fechas,
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": MENSAJE,
        })
        assert resp2.status_code == 302
        assert "/jornada/historial" in resp2.headers["Location"]

        ruta = os.path.join(test_data_dir, "jornadas", "test-employee", "2026-01.json")
        data = json.load(open(ruta, encoding="utf-8"))
        assert set(data) == set(fechas)

    def test_turnos_no_se_cortan_en_el_atributo(self, client):
        resp = client.post("/whatsapp/", data={
            "nombre_empleado": "Test Employee",
            "texto_whatsapp": MENSAJE,
        })
        doc = resp.data.decode("utf-8")
        crudo = re.search(
            r'<input[^>]*name="turnos"[^>]*value="([^"]*)"', doc
        ).group(1)
        assert '"' not in crudo
        assert "&#" in crudo
