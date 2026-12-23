from datetime import date
from modules.liquidacion import (
    _dias_entre, _salario_diario, calcular_liquidacion,
    simular_fecha, generar_carta,
)

SMLMV = 1_750_905


class TestDiasEntre:
    def test_misma_fecha(self):
        assert _dias_entre(date(2026, 1, 1), date(2026, 1, 1)) == 0

    def test_un_dia(self):
        assert _dias_entre(date(2026, 1, 1), date(2026, 1, 2)) == 1

    def test_un_anio(self):
        assert _dias_entre(date(2025, 1, 1), date(2026, 1, 1)) == 365


class TestSalarioDiario:
    def test_smlmv(self):
        assert _salario_diario(SMLMV) == SMLMV / 30

    def test_redondeo(self):
        sd = _salario_diario(1_000_000)
        assert sd == 1_000_000 / 30


class TestCalcularLiquidacion:
    def test_renuncia_un_anio(self):
        datos = {
            "salario_base": SMLMV,
            "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-06-30",
            "tipo_retiro": "renuncia",
        }
        res = calcular_liquidacion(datos)
        assert res["dias_totales"] == 545
        assert res["prima"] > 0
        assert res["cesantias"] > 0
        assert res["indemnizacion"] == 0
        assert res["total_bruto"] > 0
        assert res["total_neto"] == res["total_bruto"] - res["deducciones"]

    def test_liquidacion_con_deducciones(self):
        datos = {
            "salario_base": SMLMV,
            "fecha_ingreso": "2020-01-01",
            "fecha_retiro": "2026-06-30",
            "tipo_retiro": "renuncia",
        }
        res = calcular_liquidacion(datos)
        assert res["deduccion_salud"] == round(res["total_bruto"] * 0.04)
        assert res["deduccion_pension"] == round(res["total_bruto"] * 0.04)
        assert res["deducciones"] == res["deduccion_salud"] + res["deduccion_pension"]

    def test_despido_sin_justa_causa(self):
        datos = {
            "salario_base": SMLMV,
            "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-01-01",
            "tipo_retiro": "despido_sin_justa_causa",
        }
        res = calcular_liquidacion(datos)
        assert res["indemnizacion"] > 0

    def test_fecha_limite_pago(self):
        datos = {
            "salario_base": SMLMV,
            "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-01-01",
            "tipo_retiro": "renuncia",
        }
        res = calcular_liquidacion(datos)
        assert "fecha_limite_pago" not in res


class TestSimularFecha:
    def test_simular_futuro(self):
        datos = {
            "salario_base": SMLMV,
            "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-01-01",
            "tipo_retiro": "renuncia",
        }
        futuro = simular_fecha(datos, "2026-06-30")
        assert futuro["dias_totales"] > 365
        assert futuro["total_bruto"] > 0

    def test_simular_pasado(self):
        datos = {
            "salario_base": SMLMV,
            "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-06-01",
            "tipo_retiro": "renuncia",
        }
        pasado = simular_fecha(datos, "2025-06-01")
        assert pasado["dias_totales"] == 151


class TestGenerarCarta:
    def test_carta_contiene_datos(self):
        datos = {
            "nombre": "Juan Perez",
            "cargo": "Analista",
            "cedula": "123456789",
            "empresa": "Empresa SAS",
            "ciudad": "Bogotá",
            "fecha_ingreso": "2025-01-01",
            "fecha_retiro": "2026-06-30",
        }
        carta = generar_carta(datos)
        assert "Juan Perez" in carta
        assert "Analista" in carta
        assert "123456789" in carta
        assert "Empresa SAS" in carta
        assert "Bogotá" in carta
        assert "2026-06-30" in carta
        assert "2025-01-01" in carta

    def test_carta_sin_datos_usa_defaults(self):
        carta = generar_carta({})
        assert "[Nombre del empleado]" in carta
        assert "[Cargo]" in carta
