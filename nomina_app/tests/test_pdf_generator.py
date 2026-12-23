import pytest


class TestPdfGenerator:
    def test_generar_pdf_mes_smoke(self, test_data_dir, monkeypatch):
        monkeypatch.setattr("modules.pdf_generator.DATA_DIR", test_data_dir)

        def mock_calcular_mes(*a, **kw):
            return {
                "employee_id": "test", "periodo": "2026-06",
                "dias_laborados": 2, "total_horas": 16.0,
                "horas_ordinarias": 16.0, "horas_extra": 0.0,
                "horas_diurnas": 16.0, "horas_nocturnas": 0.0,
                "salario_base": 1750905,
                "auxilio_transporte": 16606,
                "total_devengado": 1750905,
                "deduccion_salud": 70036,
                "deduccion_pension": 70036,
                "total_deducciones": 140072,
                "porc_salud": 0.04, "porc_pension": 0.04,
                "total_bruto": 1750905,
                "total_neto": 1610833,
                "detalle_dias": [
                    {"fecha": "2026-06-01", "tipo_dia": "normal",
                     "bloques": [{"inicio": "08:00", "fin": "12:00"}],
                     "horas_diurnas": 8.0, "horas_nocturnas": 0.0,
                     "pago_bruto": 875452},
                ],
            }
        monkeypatch.setattr("modules.pdf_generator.calcular_mes", mock_calcular_mes)

        from modules.pdf_generator import generar_pdf_mes
        pdf_bytes = generar_pdf_mes("test-employee", 2026, 6)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 500

    def test_generar_pdf_liquidacion_smoke(self):
        from modules.pdf_generator import generar_pdf_liquidacion
        datos = {
            "nombre": "Test", "cargo": "Dev", "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-01-01", "tipo_retiro": "renuncia",
            "salario_base": 1750905, "dias_totales": 365,
            "salario_pendiente": 58363, "prima": 875452,
            "cesantias": 1750905, "intereses_cesantias": 210108,
            "vacaciones": 875452, "indemnizacion": 0,
            "total_bruto": 3766280, "deduccion_salud": 150651,
            "deduccion_pension": 150651, "deducciones": 301302,
            "total_neto": 3464978, "fecha_limite_pago": "2026-01-22",
        }
        pdf_bytes = generar_pdf_liquidacion(datos)
        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 500

    def test_pdf_mes_sin_empleado_no_crashea(self, monkeypatch):
        monkeypatch.setattr("modules.pdf_generator.DATA_DIR", "/nonexistent")

        def mock_calcular_mes(*a, **kw):
            raise FileNotFoundError("No data")
        monkeypatch.setattr("modules.pdf_generator.calcular_mes", mock_calcular_mes)

        from modules.pdf_generator import generar_pdf_mes
        with pytest.raises(FileNotFoundError):
            generar_pdf_mes("ghost", 2026, 6)
