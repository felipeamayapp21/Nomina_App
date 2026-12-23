from modules.documentos import (
    obtener_categorias_resumen, obtener_categoria, obtener_documento,
    listar_plantillas, obtener_plantilla, renderizar_plantilla,
    generar_pdf_plantilla,
)


class TestModulesDocumentos:
    def test_obtener_categorias_resumen(self):
        cats = obtener_categorias_resumen()
        assert len(cats) == 6
        slugs = [c["slug"] for c in cats]
        assert "documentos-que-deben-entregarte" in slugs
        assert "tus-derechos" in slugs
        assert "plantillas-descargables" in slugs

    def test_obtener_categoria_valida(self):
        cat = obtener_categoria("tus-derechos")
        assert cat is not None
        assert cat["tipo_contenido"] == "derecho"
        assert len(cat["elementos"]) == 7

    def test_obtener_categoria_invalida(self):
        assert obtener_categoria("no-existe") is None

    def test_obtener_documento_valido(self):
        doc = obtener_documento("documentos-que-deben-entregarte", "desprendible-nomina")
        assert doc is not None
        assert "Art. 57" in doc["fundamento_legal"]

    def test_obtener_documento_invalido(self):
        assert obtener_documento("no-existe", "no-existe") is None

    def test_listar_plantillas(self):
        plantillas = listar_plantillas()
        assert len(plantillas) == 7
        slugs = [p["slug"] for p in plantillas]
        assert "solicitud-certificado-laboral" in slugs
        assert "carta-de-renuncia" in slugs

    def test_obtener_plantilla_valida(self):
        p = obtener_plantilla("solicitud-certificado-laboral")
        assert p is not None
        assert len(p["campos"]) > 0

    def test_obtener_plantilla_invalida(self):
        assert obtener_plantilla("no-existe") is None

    def test_renderizar_plantilla(self):
        cuerpo = "Yo, {nombre}, C.C. {cedula}"
        datos = {"nombre": "Juan", "cedula": "123"}
        resultado = renderizar_plantilla(cuerpo, datos)
        assert resultado == "Yo, Juan, C.C. 123"

    def test_generar_pdf_plantilla(self):
        datos = {
            "nombre_completo": "Juan Perez",
            "cedula": "1234567890",
            "cargo": "Developer",
            "fecha": "2026-07-20",
            "empresa": "Test S.A.",
        }
        pdf = generar_pdf_plantilla("solicitud-certificado-laboral", datos)
        assert pdf is not None
        assert isinstance(pdf, bytes)
        assert len(pdf) > 100
        assert pdf[:4] == b'%PDF'

    def test_generar_pdf_plantilla_invalida(self):
        assert generar_pdf_plantilla("no-existe", {}) is None


class TestDocumentosRoutes:
    def test_get_index(self, client):
        resp = client.get("/documentos/")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Centro de Documentos" in html

    def test_get_categoria_documentos_deben(self, client):
        resp = client.get("/documentos/categoria/documentos-que-deben-entregarte")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Desprendible" in html

    def test_get_categoria_documentos_solicitar(self, client):
        resp = client.get("/documentos/categoria/documentos-que-puedes-solicitar")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Certificado" in html

    def test_get_categoria_invalida(self, client):
        resp = client.get("/documentos/categoria/no-existe")
        assert resp.status_code in (200, 302)

    def test_get_calendario(self, client):
        resp = client.get("/documentos/calendario")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Calendario" in html or "prestaciones" in html.lower()

    def test_get_derechos(self, client):
        resp = client.get("/documentos/derechos")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Derechos" in html or "derechos" in html.lower()

    def test_get_entes(self, client):
        resp = client.get("/documentos/entes")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Inspector" in html or "Ministerio" in html

    def test_get_detalle_documento(self, client):
        resp = client.get("/documentos/documentos-que-deben-entregarte/desprendible-nomina")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Desprendible" in html

    def test_get_plantillas(self, client):
        resp = client.get("/documentos/plantillas")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Plantillas" in html

    def test_get_ver_plantilla(self, client):
        resp = client.get("/documentos/plantilla/solicitud-certificado-laboral")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Certificado Laboral" in html

    def test_get_ver_plantilla_invalida(self, client):
        resp = client.get("/documentos/plantilla/no-existe")
        assert resp.status_code in (200, 302)

    def test_post_generar_plantilla_pdf(self, client):
        resp = client.post("/documentos/plantilla/solicitud-certificado-laboral/generar", data={
            "nombre_completo": "Juan Perez",
            "cedula": "1234567890",
            "cargo": "Developer",
            "fecha": "2026-07-20",
            "empresa": "Test S.A.",
        })
        assert resp.status_code == 200
        assert resp.content_type == "application/pdf"

    def test_post_generar_plantilla_campos_vacios(self, client):
        resp = client.post("/documentos/plantilla/solicitud-certificado-laboral/generar", data={
            "nombre_completo": "",
            "cedula": "",
            "cargo": "",
            "fecha": "",
            "empresa": "",
        })
        assert resp.status_code in (200, 302)

    def test_post_generar_plantilla_invalida(self, client):
        resp = client.post("/documentos/plantilla/no-existe/generar", data={})
        assert resp.status_code in (200, 302)

    def test_get_detalle_derecho_especifico(self, client):
        resp = client.get("/documentos/tus-derechos/jornada-maxima")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Jornada" in html

    def test_get_detalle_documento_con_plantilla(self, client):
        resp = client.get("/documentos/documentos-que-puedes-solicitar/certificado-laboral")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Descargar plantilla" in html
